"""ResumeTailor AI - FastAPI application entrypoint."""
from __future__ import annotations

import os
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.config import get_settings
from app.logging_config import configure_logging, get_logger
from app.services.file_manager import ensure_temp_dir


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    ensure_temp_dir()
    logger = get_logger("main")
    logger.info("ResumeTailor AI backend starting (provider=%s)...", get_settings().AI_PROVIDER)
    yield
    logger.info("ResumeTailor AI backend shutting down.")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="ResumeTailor AI",
        description="AI-powered resume tailoring with full document fidelity.",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(router)

    @app.get("/health")
    @app.get("/healthz")
    def root_health():
        return {"status": "ok", "provider": get_settings().AI_PROVIDER}

    # SPA static file serving for single-service production deployment
    candidate_dirs = [
        Path(__file__).resolve().parent.parent.parent / "frontend" / "dist",
        Path(__file__).resolve().parent.parent / "frontend" / "dist",
        Path(__file__).resolve().parent / "static",
        Path(os.getcwd()) / "frontend" / "dist",
        Path(os.getcwd()) / "dist",
    ]
    frontend_dir = next((d for d in candidate_dirs if d.is_dir() and (d / "index.html").exists()), None)
    if frontend_dir:
        logger = get_logger("main")
        logger.info("Serving static UI from %s", frontend_dir)
        assets_dir = frontend_dir / "assets"
        if assets_dir.is_dir():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

        @app.get("/{full_path:path}")
        async def serve_spa(full_path: str):
            if full_path.startswith("api/"):
                raise HTTPException(status_code=404, detail="API route not found")
            file_path = frontend_dir / full_path
            if file_path.is_file():
                return FileResponse(file_path)
            return FileResponse(frontend_dir / "index.html")

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    s = get_settings()
    uvicorn.run(
        "app.main:app",
        host=s.HOST,
        port=s.PORT,
        reload=False,
        workers=1,
    )
