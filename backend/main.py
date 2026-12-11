import os
import uuid
from pathlib import Path

import psutil
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.monitor import check_url, validate_public_url

app = FastAPI(title="Web Monitoring API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in os.getenv("CORS_ORIGINS", "http://localhost:8080,http://127.0.0.1:8080").split(",") if origin.strip()],
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type"],
)

_targets: dict[str, dict] = {}


class TargetCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    url: str = Field(min_length=3, max_length=2048)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:"
    return response


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/system")
async def system():
    memory = psutil.virtual_memory()
    cpu_percent = psutil.cpu_percent(interval=None)
    return {
        "cpu_percent": cpu_percent,
        "memory_percent": memory.percent,
        "memory_used_mb": round(memory.used / (1024 * 1024), 1),
        "memory_total_mb": round(memory.total / (1024 * 1024), 1),
    }


@app.get("/api/targets")
async def get_targets():
    results = []
    for target in list(_targets.values()):
        result = await check_url(target["url"])
        results.append({**target, **result})
    return results


@app.post("/api/targets", status_code=201)
async def create_target(payload: TargetCreate):
    try:
        url = await validate_public_url(payload.url.strip())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    target_id = str(uuid.uuid4())
    target = {"id": target_id, "name": payload.name.strip(), "url": url}
    _targets[target_id] = target
    return target


@app.delete("/api/targets/{target_id}", status_code=204)
async def delete_target(target_id: str):
    if target_id not in _targets:
        raise HTTPException(status_code=404, detail="Target not found")
    del _targets[target_id]
    return None


frontend_dir = Path(__file__).resolve().parents[1] / "frontend"
if frontend_dir.exists():
    css_dir = frontend_dir / "css"
    js_dir = frontend_dir / "js"
    if css_dir.exists():
        app.mount("/css", StaticFiles(directory=css_dir), name="css")
    if js_dir.exists():
        app.mount("/js", StaticFiles(directory=js_dir), name="js")

    @app.get("/")
    async def index():
        return FileResponse(frontend_dir / "index.html")
