from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

import httpx

from .data_loader import load_context_rows

CREDS_PATH = Path(__file__).resolve().parents[1] / "creds.json"
_TOKEN_CACHE: dict[str, Any] = {"token": None, "exp": 0.0}


def load_aicore_creds() -> dict[str, Any] | None:
    """Local creds.json, or Cloud Foundry env vars if the file is not deployed."""
    if CREDS_PATH.exists():
        data = json.loads(CREDS_PATH.read_text(encoding="utf-8"))
        if data.get("clientid") and data.get("clientsecret"):
            return data

    client_id = os.getenv("AICORE_CLIENT_ID", "").strip()
    client_secret = os.getenv("AICORE_CLIENT_SECRET", "").strip()
    auth_url = os.getenv("AICORE_AUTH_URL", "").strip()
    api_url = os.getenv("AICORE_BASE_URL", "").strip()
    if not (client_id and client_secret and auth_url and api_url):
        return None
    return {
        "clientid": client_id,
        "clientsecret": client_secret,
        "url": auth_url,
        "serviceurls": {"AI_API_URL": api_url},
        "resourceGroup": os.getenv("AICORE_RESOURCE_GROUP", "default").strip() or "default",
        "deploymentId": os.getenv("AICORE_DEPLOYMENT_ID", "").strip(),
    }


class RPTClient:
    """Calls SAP-RPT on AI Core, or the public playground if only a token is set."""

    def __init__(
        self,
        token: str | None = None,
        url: str | None = None,
        timeout: float = 180.0,
    ) -> None:
        self.creds = load_aicore_creds()
        self.token = token or os.getenv("RPT_API_TOKEN", "").strip()
        self.url = (url or os.getenv("RPT_API_URL", "https://rpt.cloud.sap/api/predict")).strip()
        self.timeout = timeout
        self.mode = "aicore" if self.creds else ("playground" if self.token else "off")

    @property
    def enabled(self) -> bool:
        return self.mode != "off"

    def predict_attributes(
        self,
        description: str,
        targets: list[str] | None = None,
        context_limit: int = 600,
    ) -> dict[str, Any]:
        """Predict one or more columns (default: type, group, uom)."""
        if not self.enabled:
            raise RuntimeError("RPT is not configured (missing creds.json or RPT_API_TOKEN)")

        targets = targets or ["material_type", "material_group", "uom"]
        if self.mode == "aicore":
            context_limit = int(os.getenv("RPT_CONTEXT_ROWS", "250"))
        context = load_context_rows()[:context_limit]
        rows = [
            {
                "description": r["description"][:1000],
                "material_type": r.get("material_type", ""),
                "material_group": r["material_group"],
                "uom": r.get("uom", ""),
            }
            for r in context
        ]
        query_row: dict[str, str] = {"description": description[:1000]}
        for t in targets:
            query_row[t] = "[PREDICT]"
        # Keep non-target columns empty if any
        for col in ("material_type", "material_group", "uom"):
            query_row.setdefault(col, "")
        rows.append(query_row)

        if self.mode == "aicore":
            data = self._predict_aicore(rows, targets)
        else:
            payload = {
                "rows": rows,
                "scenario": "mygo-material-reco-poc",
                "sampler_options": {"seed": 42},
                "explanations": {
                    "top_column_scores": 4,
                    "top_relevant_context_rows": 3,
                },
            }
            headers = {
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json",
            }
            with httpx.Client(timeout=self.timeout) as client:
                resp = client.post(self.url, headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()

        parsed = self._parse_multi(data, targets)
        parsed["engine"] = "rpt-aicore" if self.mode == "aicore" else "rpt"
        return parsed

    def _oauth_token(self) -> str:
        now = time.time()
        if _TOKEN_CACHE["token"] and _TOKEN_CACHE["exp"] > now + 30:
            return _TOKEN_CACHE["token"]
        creds = self.creds or {}
        auth = creds["url"].rstrip("/") + "/oauth/token"
        with httpx.Client(timeout=30) as client:
            resp = client.post(
                auth,
                data={"grant_type": "client_credentials"},
                auth=(creds["clientid"], creds["clientsecret"]),
            )
            resp.raise_for_status()
            body = resp.json()
        _TOKEN_CACHE["token"] = body["access_token"]
        _TOKEN_CACHE["exp"] = now + float(body.get("expires_in", 3600))
        return _TOKEN_CACHE["token"]

    def _predict_aicore(self, rows: list[dict[str, str]], targets: list[str]) -> dict[str, Any]:
        creds = self.creds or {}
        indexed = []
        for i, row in enumerate(rows):
            item = {"row_id": f"r{i}", **row}
            indexed.append(item)
        payload = {
            "prediction_config": {
                "target_columns": [
                    {
                        "name": name,
                        "task_type": "classification",
                        "prediction_placeholder": "[PREDICT]",
                    }
                    for name in targets
                ]
            },
            "index_column": "row_id",
            "rows": indexed,
        }
        deployment = creds.get("deploymentId") or os.getenv("AICORE_DEPLOYMENT_ID", "")
        resource_group = creds.get("resourceGroup") or os.getenv("AICORE_RESOURCE_GROUP", "default")
        url = (
            creds["serviceurls"]["AI_API_URL"].rstrip("/")
            + f"/v2/inference/deployments/{deployment}/predict"
        )
        headers = {
            "Authorization": f"Bearer {self._oauth_token()}",
            "AI-Resource-Group": resource_group,
            "Content-Type": "application/json",
        }
        with httpx.Client(timeout=self.timeout) as client:
            resp = client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            return resp.json()

    def predict_material_group(self, description: str, material_type: str = "", uom: str = "", context_limit: int = 600) -> dict[str, Any]:
        """Backward-compatible single-target helper."""
        result = self.predict_attributes(description, targets=["material_group"], context_limit=context_limit)
        g = result.get("predictions", {}).get("material_group") or {}
        return {
            "value": g.get("value"),
            "confidence": g.get("confidence"),
            "raw": result.get("raw"),
            "engine": "rpt",
        }

    def _parse_multi(self, data: dict[str, Any], targets: list[str]) -> dict[str, Any]:
        predictions: dict[str, dict[str, Any]] = {t: {"value": None, "confidence": None} for t in targets}

        # AI Core shape: predictions[0].<column>[0] = {prediction, confidence}
        block = data.get("predictions")
        if isinstance(block, list) and block and isinstance(block[0], dict):
            row = block[0]
            if any(isinstance(row.get(t), list) for t in targets):
                for t in targets:
                    cell = row.get(t)
                    if isinstance(cell, list) and cell and isinstance(cell[0], dict):
                        top = cell[0]
                        predictions[t] = {
                            "value": top.get("prediction") or top.get("value") or top.get("label"),
                            "confidence": _as_float(top.get("confidence")),
                        }
                if any(predictions[t].get("value") for t in targets):
                    return {"predictions": predictions, "raw": data, "engine": "rpt"}

        # target_predictions / targets maps
        for key in ("target_predictions", "targets", "predictions"):
            block = data.get(key)
            if isinstance(block, dict):
                for t in targets:
                    if t in block:
                        predictions[t] = _normalize_target(block[t])
            elif isinstance(block, list):
                for item in block:
                    if not isinstance(item, dict):
                        continue
                    col = item.get("column") or item.get("target") or item.get("field")
                    if col in predictions:
                        predictions[col] = _normalize_target(item)

        # rows with filled values
        if isinstance(data.get("rows"), list):
            for row in reversed(data["rows"]):
                if not isinstance(row, dict):
                    continue
                for t in targets:
                    if row.get(t) and row[t] != "[PREDICT]" and not predictions[t].get("value"):
                        predictions[t] = {
                            "value": row[t],
                            "confidence": _as_float(
                                row.get("confidence")
                                or row.get(f"{t}_confidence")
                                or row.get("score")
                            ),
                        }

        # deep scan fallback per target
        for t in targets:
            if not predictions[t].get("value"):
                found = _find_named_prediction(data, t)
                if found:
                    predictions[t] = found

        return {"predictions": predictions, "raw": data, "engine": "rpt"}


def _normalize_target(t: Any) -> dict[str, Any]:
    if isinstance(t, str):
        return {"value": t, "confidence": None}
    if isinstance(t, list) and t:
        top = t[0] if isinstance(t[0], dict) else {"value": t[0]}
        return {
            "value": top.get("label") or top.get("value") or top.get("prediction"),
            "confidence": _as_float(top.get("confidence") or top.get("probability")),
        }
    if isinstance(t, dict):
        value = t.get("prediction") or t.get("value") or t.get("label") or t.get("predicted")
        if isinstance(value, dict):
            value = value.get("value") or value.get("label")
        conf = t.get("confidence") or t.get("probability") or t.get("score")
        if conf is None and isinstance(t.get("probabilities"), dict) and value in t["probabilities"]:
            conf = t["probabilities"][value]
        return {"value": value, "confidence": _as_float(conf)}
    return {"value": None, "confidence": None}


def _as_float(v: Any) -> float | None:
    try:
        return float(v) if v is not None else None
    except (TypeError, ValueError):
        return None


def _find_named_prediction(obj: Any, name: str, depth: int = 0) -> dict[str, Any] | None:
    if depth > 6:
        return None
    if isinstance(obj, dict):
        if name in obj and obj[name] not in (None, "", "[PREDICT]"):
            val = obj[name]
            if isinstance(val, (str, int, float)):
                return {
                    "value": str(val),
                    "confidence": _as_float(obj.get("confidence") or obj.get(f"{name}_confidence")),
                }
        for v in obj.values():
            found = _find_named_prediction(v, name, depth + 1)
            if found:
                return found
    elif isinstance(obj, list):
        for item in obj:
            found = _find_named_prediction(item, name, depth + 1)
            if found:
                return found
    return None
