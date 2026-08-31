"""
Main application for the Monitoring and Logging Service.
This module creates and configures the FastAPI application for monitoring.
"""

from fastapi import FastAPI, Request, Response, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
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
from .monitoring import MonitoringService
from .config import get_monitoring_config

# Get settings
settings = get_settings()
monitoring_config = get_monitoring_config()

# Initialize monitoring service
monitoring_service = MonitoringService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for the application.
    Handles startup and shutdown events.
    """
    # Startup
    logger(level="INFO", message="Starting Monitoring and Logging Service")
    logger(level="INFO", message=f"Environment: {settings.app_env}")
    logger(level="INFO", message=f"Version: {settings.app_version}")
    
    # Initialize monitoring service
    await monitoring_service.initialize()
    
    # Log startup metrics
    logger(level="INFO", message="Monitoring and Logging Service started successfully")
    
    yield
    
    # Shutdown
    logger(level="INFO", message="Shutting down Monitoring and Logging Service")
    await monitoring_service.shutdown()
    logger(level="INFO", message="Monitoring and Logging Service shut down successfully")


def create_app() -> FastAPI:
    """
    Create and configure the FastAPI application.
    
    Returns:
        Configured FastAPI application
    """
    app = FastAPI(
        title="Monitoring and Logging Service",
        description="Comprehensive monitoring, logging, metrics collection, tracing, and alerting service",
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
        
        from fastapi.openapi.utils import get_openapi
        openapi_schema = get_openapi(
            title="Monitoring and Logging Service",
            version=settings.app_version,
            description="Comprehensive monitoring, logging, metrics collection, tracing, and alerting service",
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
        request_id = generate_id(prefix="mon")
        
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
        await monitoring_service.track_request(
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            process_time=process_time,
        )
        
        return response


def _add_exception_handlers(app: FastAPI) -> None:
    """
    Add exception handlers to the application.
    
    Args:
        app: FastAPI application
    """
    from .exceptions import (
        MonitoringException,
        LoggingException,
        MetricsException,
        AlertingException,
    )
    
    @app.exception_handler(MonitoringException)
    async def monitoring_exception_handler(request: Request, exc: MonitoringException):
        logger(
            level="ERROR",
            message=f"Monitoring exception: {str(exc)}",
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
                "error": "Monitoring error",
                "message": str(exc),
                "type": type(exc).__name__,
            }
        )
    
    @app.exception_handler(LoggingException)
    async def logging_exception_handler(request: Request, exc: LoggingException):
        logger(
            level="ERROR",
            message=f"Logging exception: {str(exc)}",
            extra={
                "path": request.url.path,
                "method": request.method,
                "exception": str(exc),
            }
        )
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "Logging error",
                "message": str(exc),
            }
        )
    
    @app.exception_handler(MetricsException)
    async def metrics_exception_handler(request: Request, exc: MetricsException):
        logger(
            level="ERROR",
            message=f"Metrics exception: {str(exc)}",
            extra={
                "path": request.url.path,
                "method": request.method,
                "exception": str(exc),
            }
        )
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "Metrics error",
                "message": str(exc),
            }
        )
    
    @app.exception_handler(AlertingException)
    async def alerting_exception_handler(request: Request, exc: AlertingException):
        logger(
            level="ERROR",
            message=f"Alerting exception: {str(exc)}",
            extra={
                "path": request.url.path,
                "method": request.method,
                "exception": str(exc),
            }
        )
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "Alerting error",
                "message": str(exc),
            }
        )
    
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
        await monitoring_service.initialize()
    
    @app.on_event("shutdown")
    async def shutdown_event():
        logger(level="INFO", message="Application shutdown event")
        # Cleanup connections, caches, etc.
        await monitoring_service.shutdown()


def _include_routers(app: FastAPI) -> None:
    """
    Include routers in the application.
    
    Args:
        app: FastAPI application
    """
    from .routes import (
        monitoring_router,
        health_router,
        metrics_router,
        admin_router,
        logs_router,
        alerts_router,
        traces_router,
    )
    
    app.include_router(health_router, prefix="/health", tags=["Health"])
    app.include_router(metrics_router, prefix="/metrics", tags=["Metrics"])
    app.include_router(admin_router, prefix="/admin", tags=["Admin"])
    app.include_router(logs_router, prefix="/api/v1/monitoring/logs", tags=["Logs"])
    app.include_router(alerts_router, prefix="/api/v1/monitoring/alerts", tags=["Alerts"])
    app.include_router(traces_router, prefix="/api/v1/monitoring/traces", tags=["Traces"])
    app.include_router(monitoring_router, prefix="/api/v1/monitoring", tags=["Monitoring"])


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
    """Basic health check."""
    return {
        "status": "healthy",
        "timestamp": get_timestamp(),
        "service": "monitoring-logging-service",
        "version": settings.app_version,
    }


@health_router.get("/detailed")
async def detailed_health_check():
    """Detailed health check with system information."""
    from shared.utils import get_system_info, get_process_info
    
    return {
        "status": "healthy",
        "timestamp": get_timestamp(),
        "service": "monitoring-logging-service",
        "version": settings.app_version,
        "system": get_system_info(),
        "process": get_process_info(),
        "dependencies": await monitoring_service.check_dependencies(),
    }


# Metrics endpoints
metrics_router = APIRouter()


@metrics_router.get("/")
async def get_metrics():
    """Get application metrics."""
    return await monitoring_service.get_metrics()


@metrics_router.get("/prometheus")
async def get_prometheus_metrics():
    """Get metrics in Prometheus format."""
    from fastapi.responses import Response
    metrics = await monitoring_service.get_prometheus_metrics()
    return Response(content=metrics, media_type="text/plain")


# Admin endpoints
admin_router = APIRouter()


@admin_router.get("/status")
async def get_admin_status():
    """Get admin status information."""
    return {
        "status": "operational",
        "timestamp": get_timestamp(),
        "service": "monitoring-logging-service",
        "version": settings.app_version,
        "environment": settings.app_env,
    }


# Create the application instance
app = create_app()


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "services.monitoring.app:app",
        host=settings.app_host,
        port=settings.app_port + 3,  # Use different port from other services
        reload=settings.app_debug,
        log_level=settings.log_level.lower(),
        access_log=True,
    )
