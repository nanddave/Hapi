"""
Main FastAPI application entry point.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from loguru import logger
import sys

from src.config.settings import settings
from src.config.redis_client import redis_client

# Configure loguru logger
logger.remove()  # Remove default handler
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level=settings.log_level,
    colorize=True,
)

# Add file handler if configured
if settings.log_file:
    logger.add(
        settings.log_file,
        rotation="100 MB",
        retention="10 days",
        compression="zip",
        level=settings.log_level,
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    """
    # Startup
    logger.info("Starting Unified API Platform...")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Debug mode: {settings.debug}")

    try:
        # Try to initialize Redis connection (non-blocking)
        try:
            redis_client.connect()
            logger.info("Redis connection initialized")
        except Exception as redis_error:
            logger.warning(f"Redis connection failed (will retry on use): {redis_error}")
            logger.warning("OAuth flows will not work until Redis is available")

        # Database will be initialized separately when we have models
        # For now, we'll skip it to avoid import errors
        # from src.config.database import init_db
        # init_db()

        logger.info("Application startup complete")
    except Exception as e:
        logger.error(f"Error during startup: {e}")
        # Don't raise - allow server to start even if Redis is down
        logger.warning("Server starting with limited functionality")

    yield

    # Shutdown
    logger.info("Shutting down Unified API Platform...")
    try:
        # Close Redis connection
        redis_client.disconnect()

        # Close database connection
        # from src.config.database import close_db
        # close_db()

        logger.info("Application shutdown complete")
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="A unified API platform for integrating multiple third-party services",
    version="1.0.0",
    docs_url="/docs" if settings.enable_api_docs else None,
    redoc_url="/redoc" if settings.enable_api_docs else None,
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_credentials,
    allow_methods=settings.cors_methods,
    allow_headers=settings.cors_headers,
)


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint - API information."""
    return {
        "name": settings.app_name,
        "version": "1.0.0",
        "status": "running",
        "environment": settings.environment,
        "docs_url": "/docs" if settings.enable_api_docs else None,
    }


# Health check endpoint
@app.get("/health")
async def health_check():
    """
    Health check endpoint for monitoring and load balancers.
    """
    try:
        # Check Redis connection
        redis_client.get_client().ping()
        redis_status = "healthy"
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
        redis_status = "unhealthy"

    # Database health check will be added later
    # try:
    #     from src.config.database import engine
    #     with engine.connect() as conn:
    #         conn.execute("SELECT 1")
    #     database_status = "healthy"
    # except Exception as e:
    #     logger.error(f"Database health check failed: {e}")
    #     database_status = "unhealthy"

    overall_status = "healthy" if redis_status == "healthy" else "degraded"

    return {
        "status": overall_status,
        "services": {
            "redis": redis_status,
            # "database": database_status,
        },
    }


# API versioning prefix
@app.get("/api/v1")
async def api_v1_root():
    """API v1 root endpoint."""
    return {
        "version": "1.0",
        "endpoints": {
            "auth": "/api/v1/auth",
            "connectors": "/api/v1/connectors",
            "execute": "/api/v1/execute",
            "logs": "/api/v1/logs",
        },
    }


# Include routers
from src.api import auth, connectors, execute, logs
app.include_router(auth.router, prefix="/api/v1", tags=["Authentication"])
app.include_router(connectors.router, prefix="/api/v1", tags=["Connectors"])
app.include_router(execute.router, prefix="/api/v1", tags=["Execute"])
app.include_router(logs.router, prefix="/api/v1", tags=["Logs"])


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for unhandled errors."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An internal server error occurred",
                "details": str(exc) if settings.debug else None,
            },
        },
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )
