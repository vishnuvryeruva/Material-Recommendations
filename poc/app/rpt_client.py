from __future__ import annotations

import os
from typing import Any

import httpx

from .data_loader import load_context_rows


class RPTClient:
    """Calls SAP-RPT playground (or AI Core-compatible predict URL)."""

    def __init__(
        self,
        token: str | None = None,
        url: str | None = None,
        timeout: float = 90.0,
    ) -> None:
        self.token = token or os.getenv("RPT_API_TOKEN", "").strip()
        self.url = (url or os.getenv("RPT_API_URL", "https://rpt.cloud.sap/api/predict")).strip()
        self.timeout = timeout

    @property
    def enabled(self) -> bool:
        return bool(self.token)

    def predict_attributes(
        self,
        description: str,
        targets: list[str] | None = None,
        context_limit: int = 600,
    ) -> dict[str, Any]:
        """Predict one or more columns (default: type, group, uom)."""
        if not self.enabled:
            raise RuntimeError("RPT_API_TOKEN is not set")

        targets = targets or ["material_type", "material_group", "uom"]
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

        return self._parse_multi(data, targets)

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
