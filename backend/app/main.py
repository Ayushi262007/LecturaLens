# pyrefly: ignore [missing-import]
from fastapi import FastAPI
# pyrefly: ignore [missing-import]
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
# pyrefly: ignore [missing-import]
import uvicorn

from backend.app.core.config import settings
from backend.app.core.logger import logger
from backend.app.core.middleware import error_handling_middleware
from backend.app.api.health import router as health_router
from backend.app.api.upload import router as upload_router
from backend.app.api.fusion import router as fusion_router
from backend.app.api.rag import router as rag_router
from backend.app.api.llm import router as llm_router
from backend.app.api.adaptive import router as adaptive_router
from backend.app.api.evaluation import router as evaluation_router
from backend.app.api.platform import router as platform_router
from backend.app.core.api_gateway import router as gateway_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application startup and shutdown events.
    """
    # Startup
    logger.info("Starting up AI Video Understanding System...")
    _initialize_directories()
    yield
    # Shutdown
    logger.info("Shutting down AI Video Understanding System...")

def _initialize_directories():
    """
    Ensures that all necessary storage directories exist.
    """
    directories = [
        settings.UPLOAD_DIR,
        settings.AUDIO_DIR,
        settings.FRAMES_DIR,
        settings.METADATA_DIR,
        settings.THUMBNAIL_DIR
    ]
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        logger.debug(f"Ensured directory exists: {directory}")

def create_app() -> FastAPI:
    """
    Application factory.
    Why it exists: Centralizes the setup of FastAPI application.
    Responsibilities: Middleware setup, router inclusion, lifespan management.
    How it connects: Serves as the WSGI/ASGI entry point for uvicorn.
    Future AI Modules: Will include routers for transcription, RAG, summarization APIs.
    """
    app = FastAPI(
        title=settings.PROJECT_NAME,
        openapi_url=f"{settings.API_V1_STR}/openapi.json",
        lifespan=lifespan
    )

    # CORS Middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Error Handling Middleware
    app.middleware("http")(error_handling_middleware)

    # Include routers
    app.include_router(health_router, prefix=settings.API_V1_STR, tags=["System"])
    app.include_router(upload_router, prefix=settings.API_V1_STR, tags=["Upload"])
    app.include_router(fusion_router, prefix=settings.API_V1_STR, tags=["Knowledge Fusion"])
    app.include_router(rag_router, prefix=settings.API_V1_STR, tags=["RAG Engine"])
    app.include_router(llm_router, prefix=settings.API_V1_STR, tags=["LLM Reasoning"])
    app.include_router(adaptive_router, prefix=settings.API_V1_STR, tags=["Adaptive Learning"])
    app.include_router(evaluation_router, prefix=settings.API_V1_STR, tags=["Evaluation & Benchmarking"])
    app.include_router(platform_router, prefix=settings.API_V1_STR, tags=["Platform Operations"])
    app.include_router(gateway_router, prefix=settings.API_V1_STR, tags=["Gateway"])

    return app

app = create_app()

@app.get("/", include_in_schema=False)
async def root_redirect():
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/docs")

if __name__ == "__main__":
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)
