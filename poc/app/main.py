from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .data_loader import connect, load_sample_queries
from .recommend import recommend
from .rpt_client import RPTClient

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.db = connect()
    yield
    app.state.db.close()


app = FastAPI(
    title="Mygo Material Recommendation PoC",
    description="RPT-1.6 (or heuristic) material group prediction + inventory recommendations",
    version="0.1.0",
    lifespan=lifespan,
)


class RecommendRequest(BaseModel):
    query: str = Field(..., min_length=2, description="Free-text item / material description")
    material_type: str = ""
    uom: str = ""
    use_rpt: bool = True
    min_confidence: float | None = None
    max_materials: int | None = Field(default=None, ge=1, le=50)


@app.get("/api/health")
def health():
    rpt = RPTClient()
    return {
        "ok": True,
        "rpt_enabled": rpt.enabled,
        "rpt_mode": rpt.mode,
        "rpt_url": rpt.url,
        "min_confidence": float(os.getenv("MIN_CONFIDENCE", "0.35")),
    }


@app.get("/api/samples")
def samples():
    return {"queries": load_sample_queries()}


@app.post("/api/recommend")
def api_recommend(body: RecommendRequest):
    try:
        return recommend(
            app.state.db,
            query=body.query,
            material_type=body.material_type,
            uom=body.uom,
            use_rpt=body.use_rpt,
            min_confidence=body.min_confidence,
            max_materials=body.max_materials,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/api/recommend")
def api_recommend_get(
    q: str = Query(..., min_length=2),
    use_rpt: bool = True,
    min_confidence: float | None = None,
):
    try:
        return recommend(
            app.state.db,
            query=q,
            use_rpt=use_rpt,
            min_confidence=min_confidence,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc


static_dir = ROOT / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/")
def index():
    return FileResponse(static_dir / "index.html")
