from __future__ import annotations

import os
import sqlite3
from collections import Counter
from typing import Any

from .data_loader import load_groups, search_materials, tokens
from .rpt_client import RPTClient


def heuristic_predict_group(query: str, top_k: int = 5) -> list[dict[str, Any]]:
    """Offline fallback: rank material groups by token overlap with samples/names."""
    q_tokens = tokens(query)
    if not q_tokens:
        return []

    scored: list[dict[str, Any]] = []
    for g in load_groups():
        corpus = " ".join(
            [
                g.get("material_group", ""),
                g.get("group_name", ""),
                " ".join(g.get("sample_descriptions") or []),
            ]
        )
        g_tokens = tokens(corpus)
        if not g_tokens:
            continue
        overlap = q_tokens & g_tokens
        if not overlap:
            continue
        score = len(overlap) / max(1, len(q_tokens))
        score += 0.15 * len(overlap) / max(1, len(g_tokens))
        scored.append(
            {
                "material_group": g["material_group"],
                "group_name": g.get("group_name") or g["material_group"],
                "confidence": round(min(0.95, score), 4),
                "matched_tokens": sorted(overlap),
                "material_count": g.get("count"),
            }
        )

    scored.sort(key=lambda x: (-x["confidence"], -(x.get("material_count") or 0)))
    return scored[:top_k]


def _mode_with_confidence(values: list[str]) -> tuple[str | None, float]:
    vals = [v for v in values if v]
    if not vals:
        return None, 0.0
    counts = Counter(vals)
    value, n = counts.most_common(1)[0]
    return value, round(n / len(vals), 4)


def heuristic_from_master(conn: sqlite3.Connection, query: str, limit: int = 40) -> dict[str, Any]:
    """
    Go against material master directly: prefer a strong group match from
    catalog labels, then vote Material Type / Base UoM from neighbors in that group.
    """
    group_hints = heuristic_predict_group(query, top_k=3)
    preferred_group = group_hints[0]["material_group"] if group_hints else None
    preferred_group_conf = float(group_hints[0]["confidence"]) if group_hints else 0.0

    neighbors: list[dict[str, Any]] = []
    if preferred_group and preferred_group_conf >= 0.3:
        neighbors = search_materials(conn, query, material_group=preferred_group, limit=limit)
        if len(neighbors) < 5:
            neighbors = search_materials(conn, query="", material_group=preferred_group, limit=limit)

    if not neighbors:
        neighbors = search_materials(conn, query, material_group=None, limit=limit)

    types = [n.get("material_type") or "" for n in neighbors]
    groups = [n.get("material_group") or "" for n in neighbors]
    uoms = [n.get("uom") or "" for n in neighbors]

    mt, mt_c = _mode_with_confidence(types)
    mg_vote, mg_vote_c = _mode_with_confidence(groups)
    uom, uom_c = _mode_with_confidence(uoms)

    if preferred_group and preferred_group_conf >= 0.3:
        mg, mg_c = preferred_group, preferred_group_conf
    else:
        mg, mg_c = mg_vote, mg_vote_c

    group_meta = next((g for g in load_groups() if g["material_group"] == mg), None)
    return {
        "engine": "heuristic-master",
        "neighbors_used": len(neighbors),
        "predictions": {
            "material_type": {"value": mt, "confidence": mt_c, "label": "Material Type"},
            "material_group": {
                "value": mg,
                "confidence": mg_c,
                "label": "Material Group",
                "group_name": (group_meta or {}).get("group_name")
                or (group_hints[0].get("group_name") if group_hints else mg),
            },
            "uom": {"value": uom, "confidence": uom_c, "label": "Base Unit of Measure"},
        },
        "neighbors": neighbors[:15],
    }


def recommend(
    conn: sqlite3.Connection,
    query: str,
    material_type: str = "",
    uom: str = "",
    use_rpt: bool = True,
    min_confidence: float | None = None,
    max_materials: int | None = None,
) -> dict[str, Any]:
    query = (query or "").strip()
    if not query:
        raise ValueError("query text is required")

    min_conf = float(min_confidence if min_confidence is not None else os.getenv("MIN_CONFIDENCE", "0.35"))
    max_mats = int(max_materials if max_materials is not None else os.getenv("MAX_MATERIALS", "15"))

    rpt = RPTClient()
    engine = "heuristic-master"
    predictions: dict[str, Any]
    raw = None
    rpt_error = None

    if use_rpt and rpt.enabled:
        try:
            result = rpt.predict_attributes(query)
            predictions = result["predictions"]
            # enrich group name
            mg = (predictions.get("material_group") or {}).get("value")
            group_meta = next((g for g in load_groups() if g["material_group"] == mg), None)
            if predictions.get("material_group"):
                predictions["material_group"]["group_name"] = (group_meta or {}).get("group_name") or mg
                predictions["material_group"]["label"] = "Material Group"
            if predictions.get("material_type"):
                predictions["material_type"]["label"] = "Material Type"
            if predictions.get("uom"):
                predictions["uom"]["label"] = "Base Unit of Measure"
            # fill missing confidences
            for p in predictions.values():
                if p.get("confidence") is None and p.get("value"):
                    p["confidence"] = 0.5
            engine = "rpt"
            raw = result.get("raw")
        except Exception as exc:  # noqa: BLE001
            rpt_error = str(exc)
            fallback = heuristic_from_master(conn, query)
            predictions = fallback["predictions"]
            engine = "heuristic-master"
    else:
        fallback = heuristic_from_master(conn, query)
        predictions = fallback["predictions"]
        engine = fallback["engine"]

    # Inventory recommendations: prefer predicted group filter
    mg_value = (predictions.get("material_group") or {}).get("value")
    materials = search_materials(conn, query, material_group=mg_value, limit=max_mats)
    if len(materials) < 3 and mg_value:
        materials = search_materials(conn, query="", material_group=mg_value, limit=max_mats)
    if not materials:
        materials = search_materials(conn, query, material_group=None, limit=max_mats)

    # Valid = each attribute at/above threshold (or missing treated as invalid)
    attrs = []
    for key in ("material_type", "material_group", "uom"):
        p = predictions.get(key) or {}
        conf = float(p.get("confidence") or 0)
        attrs.append(
            {
                **p,
                "key": key,
                "valid": bool(p.get("value")) and conf >= min_conf,
            }
        )

    overall_valid = all(a["valid"] for a in attrs if a.get("value"))
    # Show materials if group is valid (primary filter)
    group_valid = next((a["valid"] for a in attrs if a["key"] == "material_group"), False)
    valid_materials = materials if group_valid else []

    # Legacy shape for older UI bits
    group_pred = predictions.get("material_group") or {}
    alternate_groups = [
        g
        for g in heuristic_predict_group(query, top_k=5)
        if g["material_group"] != group_pred.get("value")
    ]

    return {
        "query": query,
        "engine": engine,
        "predictions": {
            "material_type": next(a for a in attrs if a["key"] == "material_type"),
            "material_group": next(a for a in attrs if a["key"] == "material_group"),
            "uom": next(a for a in attrs if a["key"] == "uom"),
        },
        "attributes": attrs,
        "group": {
            "material_group": group_pred.get("value"),
            "group_name": group_pred.get("group_name") or group_pred.get("value"),
            "confidence": group_pred.get("confidence"),
            "engine": engine,
        },
        "alternate_groups": alternate_groups,
        "materials": materials,
        "valid_materials": valid_materials,
        "min_confidence": min_conf,
        "rpt_enabled": rpt.enabled,
        "rpt_error": rpt_error,
        "overall_valid": overall_valid,
        "note": (
            None
            if group_valid
            else "Material Group confidence below threshold; inventory recommendations hidden."
        ),
        "raw": raw,
    }
