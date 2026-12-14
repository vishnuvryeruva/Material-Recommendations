from __future__ import annotations

import csv
import json
import re
import sqlite3
from functools import lru_cache
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DB_PATH = DATA_DIR / "materials.db"
CONTEXT_CSV = DATA_DIR / "rpt_context.csv"
GROUPS_JSON = DATA_DIR / "groups.json"
SAMPLE_QUERIES = DATA_DIR / "sample_queries.json"


def norm(text: str) -> str:
    return re.sub(r"[^A-Z0-9]+", " ", (text or "").upper()).strip()


STOPWORDS = {
    "THE",
    "AND",
    "FOR",
    "WITH",
    "FROM",
    "INTO",
    "TYPE",
    "SIZE",
    "SET",
    "DIA",
    "MM",
    "NOS",
    "EACH",
    "PER",
}


def tokens(text: str) -> set[str]:
    return {t for t in norm(text).split() if len(t) > 2 and t not in STOPWORDS}


@lru_cache(maxsize=1)
def load_context_rows() -> list[dict]:
    if not CONTEXT_CSV.exists():
        raise FileNotFoundError(f"Missing {CONTEXT_CSV}. Run scripts/prepare_data.py first.")
    with CONTEXT_CSV.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


@lru_cache(maxsize=1)
def load_groups() -> list[dict]:
    if not GROUPS_JSON.exists():
        return []
    return json.loads(GROUPS_JSON.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def load_sample_queries() -> list[str]:
    if not SAMPLE_QUERIES.exists():
        return []
    return json.loads(SAMPLE_QUERIES.read_text(encoding="utf-8"))


def connect() -> sqlite3.Connection:
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Missing {DB_PATH}. Run scripts/prepare_data.py first.")
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def search_materials(
    conn: sqlite3.Connection,
    query: str,
    material_group: str | None = None,
    limit: int = 15,
) -> list[dict]:
    q_tokens = list(tokens(query))
    params: list = []
    where = ["1=1"]
    if material_group:
        where.append("material_group = ?")
        params.append(material_group)

    # Prefer token AND matches inside group; fall back to OR / group-only
    rows: list[sqlite3.Row] = []
    if q_tokens:
        like_clauses = " AND ".join(["desc_norm LIKE ?" for _ in q_tokens])
        sql = f"""
            SELECT material, material_type, material_group, group_name,
                   description, uom, ext_material_group
            FROM materials
            WHERE {' AND '.join(where)} AND ({like_clauses})
            LIMIT ?
        """
        params_and = params + [f"%{t}%" for t in q_tokens] + [limit]
        rows = list(conn.execute(sql, params_and))

        if len(rows) < limit:
            like_or = " OR ".join(["desc_norm LIKE ?" for _ in q_tokens[:6]])
            sql_or = f"""
                SELECT material, material_type, material_group, group_name,
                       description, uom, ext_material_group
                FROM materials
                WHERE {' AND '.join(where)} AND ({like_or})
                LIMIT ?
            """
            params_or = params + [f"%{t}%" for t in q_tokens[:6]] + [limit]
            seen = {r["material"] for r in rows}
            for r in conn.execute(sql_or, params_or):
                if r["material"] not in seen:
                    rows.append(r)
                    seen.add(r["material"])
                if len(rows) >= limit:
                    break

    if not rows:
        sql = f"""
            SELECT material, material_type, material_group, group_name,
                   description, uom, ext_material_group
            FROM materials
            WHERE {' AND '.join(where)}
            LIMIT ?
        """
        rows = list(conn.execute(sql, params + [limit]))

    return [dict(r) for r in rows[:limit]]
