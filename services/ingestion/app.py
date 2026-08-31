"""
Main application for the Data Ingestion Service.
This module creates and configures the FastAPI application.
"""

from fastapi import FastAPI, Request, Response, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.openapi.utils import get_openapi
from contextlib import asynccontextmanager
from typing import Optional, Dict, Any
import logging
import time
import json
from datetime import datetime
import sys
import os

# Add parent directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from shared.utils import logger, get_timestamp, generate_id, measure_time
from shared.exceptions import BaseException
from config.settings import get_settings
from .monitoring import IngestionMonitor
from .config import get_ingestion_config

# Get settings
settings = get_settings()
ingestion_config = get_ingestion_config()

# Initialize monitoring
monitor = IngestionMonitor()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for the application.
    Handles startup and shutdown events.
    """
    # Startup
    logger(level="INFO", message="Starting Data Ingestion Service")
    logger(level="INFO", message=f"Environment: {settings.app_env}")
    logger(level="INFO", message=f"Version: {settings.app_version}")
    
    # Initialize monitoring
    await monitor.initialize()
    
    # Log startup metrics
    logger(level="INFO", message="Data Ingestion Service started successfully")
    
    yield
    
    # Shutdown
    logger(level="INFO", message="Shutting down Data Ingestion Service")
    await monitor.shutdown()
    logger(level="INFO", message="Data Ingestion Service shut down successfully")


def create_app() -> FastAPI:
    """
    Create and configure the FastAPI application.
    
    Returns:
        Configured FastAPI application
    """
    app = FastAPI(
        title="Data Ingestion Service",
        description="Comprehensive data ingestion service for multi-source data collection",
        version=settings.app_version,
        docs_url="/docs" if settings.app_debug else None,
        redoc_url="/redoc" if settings.app_debug else None,
        openapi_url="/openapi.json" if settings.app_debug else None,
        lifespan=lifespan,
    )
    
    # Add middleware
    _add_middleware(app)
    
    # Add exception handlers
    _add_exception_handlers(app)
    
    # Add event handlers
    _add_event_handlers(app)
    
    # Include routers
    _include_routers(app)
    
    # Add static files
    _add_static_files(app)
    
    # Custom OpenAPI configuration
    def custom_openapi():
        if app.openapi_schema:
            return app.openapi_schema
        
        openapi_schema = get_openapi(
            title="Data Ingestion Service",
            version=settings.app_version,
            description="Comprehensive data ingestion service for multi-source data collection",
            routes=app.routes,
        )
        
        # Add custom information
        openapi_schema["info"]["x-api-version"] = settings.app_version
        openapi_schema["info"]["x-environment"] = settings.app_env
        openapi_schema["info"]["contact"] = {
            "name": "Data Pipeline Team",
            "email": "support@datapipeline.com",
        }
        
        app.openapi_schema = openapi_schema
        return app.openapi_schema
    
    app.openapi = custom_openapi
    
    return app


def _add_middleware(app: FastAPI) -> None:
    """
    Add middleware to the application.
    
    Args:
        app: FastAPI application
    """
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"] if settings.app_debug else ["https://yourdomain.com"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # GZip middleware
    app.add_middleware(GZipMiddleware, minimum_size=1000)
    
    # Custom middleware for request logging
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        start_time = time.time()
        
        # Generate request ID
        request_id = generate_id(prefix="req")
        
        # Log request
        logger(
            level="INFO",
            message=f"Incoming request: {request.method} {request.url.path}",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "client": request.client.host if request.client else None,
            }
        )
        
        # Process request
        try:
            response = await call_next(request)
        except Exception as e:
            # Log error
            logger(
                level="ERROR",
                message=f"Request failed: {str(e)}",
                extra={
                    "request_id": request_id,
                    "error": str(e),
                    "type": type(e).__name__,
                }
            )
            raise
        
        # Calculate processing time
        process_time = time.time() - start_time
        
        # Add custom headers
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = str(process_time)
        response.headers["X-API-Version"] = settings.app_version
        
        # Log response
        logger(
            level="INFO",
            message=f"Request completed: {request.method} {request.url.path}",
            extra={
                "request_id": request_id,
                "status_code": response.status_code,
                "process_time": process_time,
            }
        )
        
        # Track metrics
        await monitor.track_request(
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            process_time=process_time,
        )
        
        return response
    
    # Rate limiting middleware
    @app.middleware("http")
    async def rate_limit_middleware(request: Request, call_next):
        # Check rate limit
        client_ip = request.client.host if request.client else "unknown"
        
        if not await monitor.check_rate_limit(client_ip):
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "error": "Rate limit exceeded",
                    "message": "Too many requests, please try again later",
                    "retry_after": 60,
                }
            )
        
        return await call_next(request)
    
    # Authentication middleware
    @app.middleware("http")
    async def auth_middleware(request: Request, call_next):
        # Skip auth for health check and docs
        if request.url.path in ["/health", "/docs", "/redoc", "/openapi.json"]:
            return await call_next(request)
        
        # Check authentication
        auth_header = request.headers.get("Authorization")
        
        if not auth_header:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={
                    "error": "Authentication required",
                    "message": "Please provide valid authentication credentials",
                }
            )
        
        # Validate token (simplified - implement proper JWT validation)
        if not auth_header.startswith("Bearer "):
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={
                    "error": "Invalid authentication format",
                    "message": "Authorization header must be in format: Bearer <token>",
                }
            )
        
        token = auth_header[7:]  # Remove "Bearer " prefix
        
        # Validate token (implement proper validation)
        if not await monitor.validate_token(token):
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={
                    "error": "Invalid token",
                    "message": "The provided token is invalid or expired",
                }
            )
        
        return await call_next(request)


def _add_exception_handlers(app: FastAPI) -> None:
    """
    Add exception handlers to the application.
    
    Args:
        app: FastAPI application
    """
    @app.exception_handler(BaseException)
    async def base_exception_handler(request: Request, exc: BaseException):
        logger(
            level="ERROR",
            message=f"Base exception: {str(exc)}",
            extra={
                "path": request.url.path,
                "method": request.method,
                "exception": str(exc),
                "type": type(exc).__name__,
            }
        )
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "Internal server error",
                "message": str(exc),
                "type": type(exc).__name__,
            }
        )
    
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        logger(
            level="WARNING",
            message=f"HTTP exception: {exc.status_code} - {exc.detail}",
            extra={
                "path": request.url.path,
                "method": request.method,
                "status_code": exc.status_code,
            }
        )
        
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.detail,
                "status_code": exc.status_code,
            }
        )
    
    @app.exception_handler(ValueError)
    async def value_error_handler(request: Request, exc: ValueError):
        logger(
            level="WARNING",
            message=f"Value error: {str(exc)}",
            extra={
                "path": request.url.path,
                "method": request.method,
                "error": str(exc),
            }
        )
        
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": "Invalid value",
                "message": str(exc),
            }
        )
    
    @app.exception_handler(KeyError)
    async def key_error_handler(request: Request, exc: KeyError):
        logger(
            level="WARNING",
            message=f"Key error: {str(exc)}",
            extra={
                "path": request.url.path,
                "method": request.method,
                "key": str(exc),
            }
        )
        
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": "Missing required field",
                "message": f"Required field '{exc.args[0]}' is missing",
            }
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        logger(
            level="ERROR",
            message=f"Unhandled exception: {str(exc)}",
            extra={
                "path": request.url.path,
                "method": request.method,
                "exception": str(exc),
                "type": type(exc).__name__,
            }
        )
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "Internal server error",
                "message": "An unexpected error occurred",
                "type": type(exc).__name__,
            }
        )


def _add_event_handlers(app: FastAPI) -> None:
    """
    Add event handlers to the application.
    
    Args:
        app: FastAPI application
    """
    @app.on_event("startup")
    async def startup_event():
        logger(level="INFO", message="Application startup event")
        # Initialize connections, caches, etc.
        await monitor.initialize()
    
    @app.on_event("shutdown")
    async def shutdown_event():
        logger(level="INFO", message="Application shutdown event")
        # Cleanup connections, caches, etc.
        await monitor.shutdown()


def _include_routers(app: FastAPI) -> None:
    """
    Include routers in the application.
    
    Args:
        app: FastAPI application
    """
    from .routes import ingestion_router, health_router, metrics_router, admin_router
    
    app.include_router(health_router, prefix="/health", tags=["Health"])
    app.include_router(metrics_router, prefix="/metrics", tags=["Metrics"])
    app.include_router(admin_router, prefix="/admin", tags=["Admin"])
    app.include_router(ingestion_router, prefix="/api/v1/ingestion", tags=["Ingestion"])


def _add_static_files(app: FastAPI) -> None:
    """
    Add static file serving to the application.
    
    Args:
        app: FastAPI application
    """
    # Create static directory if it doesn't exist
    static_dir = settings.project_root / "static"
    static_dir.mkdir(exist_ok=True)
    
    # Mount static files
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


# Health check endpoints
from fastapi import APIRouter

health_router = APIRouter()


@health_router.get("/")
async def health_check():
    """
    Basic health check endpoint.
    """
    return {
        "status": "healthy",
        "timestamp": get_timestamp(),
        "service": "data-ingestion-service",
        "version": settings.app_version,
    }


@health_router.get("/detailed")
async def detailed_health_check():
    """
    Detailed health check endpoint with system information.
    """
    from shared.utils import get_system_info, get_process_info
    
    return {
        "status": "healthy",
        "timestamp": get_timestamp(),
        "service": "data-ingestion-service",
        "version": settings.app_version,
        "system": get_system_info(),
        "process": get_process_info(),
        "dependencies": {
            "database": await monitor.check_database_health(),
            "redis": await monitor.check_redis_health(),
            "kafka": await monitor.check_kafka_health(),
        },
    }


@health_router.get("/ready")
async def readiness_check():
    """
    Readiness check endpoint.
    """
    is_ready = await monitor.check_readiness()
    
    if is_ready:
        return {
            "status": "ready",
            "timestamp": get_timestamp(),
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service is not ready"
        )


@health_router.get("/live")
async def liveness_check():
    """
    Liveness check endpoint.
    """
    is_alive = await monitor.check_liveness()
    
    if is_alive:
        return {
            "status": "alive",
            "timestamp": get_timestamp(),
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service is not alive"
        )


# Metrics endpoints
metrics_router = APIRouter()


@metrics_router.get("/")
async def get_metrics():
    """
    Get application metrics.
    """
    return await monitor.get_metrics()


@metrics_router.get("/prometheus")
async def get_prometheus_metrics():
    """
    Get metrics in Prometheus format.
    """
    metrics = await monitor.get_prometheus_metrics()
    return Response(content=metrics, media_type="text/plain")


@metrics_router.get("/performance")
async def get_performance_metrics():
    """
    Get performance metrics.
    """
    return await monitor.get_performance_metrics()


@metrics_router.get("/ingestion")
async def get_ingestion_metrics():
    """
    Get ingestion-specific metrics.
    """
    return await monitor.get_ingestion_metrics()


# Admin endpoints
admin_router = APIRouter()


@admin_router.get("/status")
async def get_admin_status():
    """
    Get admin status information.
    """
    return {
        "status": "operational",
        "timestamp": get_timestamp(),
        "service": "data-ingestion-service",
        "version": settings.app_version,
        "environment": settings.app_env,
        "configuration": {
            "debug": settings.app_debug,
            "features": {
                "ingestion": settings.feature_ingestion_enabled,
                "processing": settings.feature_processing_enabled,
                "analytics": settings.feature_analytics_enabled,
                "monitoring": settings.feature_monitoring_enabled,
            },
        },
    }


@admin_router.get("/config")
async def get_admin_config():
    """
    Get admin configuration (sensitive data redacted).
    """
    config = ingestion_config.dict()
    
    # Redact sensitive information
    sensitive_keys = ["password", "secret", "key", "token"]
    for key in list(config.keys()):
        if any(sensitive in key.lower() for sensitive in sensitive_keys):
            config[key] = "********"
    
    return config


@admin_router.post("/reload")
async def reload_config():
    """
    Reload configuration.
    """
    # Implement config reload logic
    await monitor.reload_config()
    
    return {
        "status": "success",
        "message": "Configuration reloaded successfully",
        "timestamp": get_timestamp(),
    }


@admin_router.post("/shutdown")
async def shutdown_service():
    """
    Shutdown the service gracefully.
    """
    logger(level="WARNING", message="Shutdown requested via admin endpoint")
    
    # Implement graceful shutdown
    await monitor.shutdown()
    
    return {
        "status": "success",
        "message": "Service shutdown initiated",
        "timestamp": get_timestamp(),
    }


# Create the application instance
app = create_app()


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "services.ingestion.app:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.app_debug,
        log_level=settings.log_level.lower(),
        access_log=True,
    )
