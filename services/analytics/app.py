"""
Main application for the Analytics Dashboard Service.
This module creates and configures the FastAPI application for analytics.
"""

from fastapi import FastAPI, Request, Response, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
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
from .monitoring import AnalyticsMonitor
from .config import get_analytics_config

# Get settings
settings = get_settings()
analytics_config = get_analytics_config()

# Initialize monitoring
monitor = AnalyticsMonitor()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for the application.
    Handles startup and shutdown events.
    """
    # Startup
    logger(level="INFO", message="Starting Analytics Dashboard Service")
    logger(level="INFO", message=f"Environment: {settings.app_env}")
    logger(level="INFO", message=f"Version: {settings.app_version}")
    
    # Initialize monitoring
    await monitor.initialize()
    
    # Initialize query engines
    await monitor.initialize_query_engines()
    
    # Log startup metrics
    logger(level="INFO", message="Analytics Dashboard Service started successfully")
    
    yield
    
    # Shutdown
    logger(level="INFO", message="Shutting down Analytics Dashboard Service")
    await monitor.shutdown()
    logger(level="INFO", message="Analytics Dashboard Service shut down successfully")


def create_app() -> FastAPI:
    """
    Create and configure the FastAPI application.
    
    Returns:
        Configured FastAPI application
    """
    app = FastAPI(
        title="Analytics Dashboard Service",
        description="Comprehensive analytics dashboard for data visualization and reporting",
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
            title="Analytics Dashboard Service",
            version=settings.app_version,
            description="Comprehensive analytics dashboard for data visualization and reporting",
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
        request_id = generate_id(prefix="analytics")
        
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


def _add_exception_handlers(app: FastAPI) -> None:
    """
    Add exception handlers to the application.
    
    Args:
        app: FastAPI application
    """
    from .exceptions import (
        AnalyticsException,
        QueryException,
        VisualizationException,
        CalculationException,
        ExportException,
    )
    
    @app.exception_handler(AnalyticsException)
    async def analytics_exception_handler(request: Request, exc: AnalyticsException):
        logger(
            level="ERROR",
            message=f"Analytics exception: {str(exc)}",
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
                "error": "Analytics error",
                "message": str(exc),
                "type": type(exc).__name__,
            }
        )
    
    @app.exception_handler(QueryException)
    async def query_exception_handler(request: Request, exc: QueryException):
        logger(
            level="ERROR",
            message=f"Query exception: {str(exc)}",
            extra={
                "path": request.url.path,
                "method": request.method,
                "exception": str(exc),
            }
        )
        
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": "Query error",
                "message": str(exc),
            }
        )
    
    @app.exception_handler(VisualizationException)
    async def visualization_exception_handler(request: Request, exc: VisualizationException):
        logger(
            level="ERROR",
            message=f"Visualization exception: {str(exc)}",
            extra={
                "path": request.url.path,
                "method": request.method,
                "exception": str(exc),
            }
        )
        
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "error": "Visualization error",
                "message": str(exc),
            }
        )
    
    @app.exception_handler(CalculationException)
    async def calculation_exception_handler(request: Request, exc: CalculationException):
        logger(
            level="ERROR",
            message=f"Calculation exception: {str(exc)}",
            extra={
                "path": request.url.path,
                "method": request.method,
                "exception": str(exc),
            }
        )
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "Calculation error",
                "message": str(exc),
            }
        )
    
    @app.exception_handler(ExportException)
    async def export_exception_handler(request: Request, exc: ExportException):
        logger(
            level="ERROR",
            message=f"Export exception: {str(exc)}",
            extra={
                "path": request.url.path,
                "method": request.method,
                "exception": str(exc),
            }
        )
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "Export error",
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
        # Initialize connections, caches, query engines, etc.
        await monitor.initialize()
        await monitor.initialize_query_engines()
    
    @app.on_event("shutdown")
    async def shutdown_event():
        logger(level="INFO", message="Application shutdown event")
        # Cleanup connections, caches, query engines, etc.
        await monitor.shutdown()


def _include_routers(app: FastAPI) -> None:
    """
    Include routers in the application.
    
    Args:
        app: FastAPI application
    """
    from .routes import (
        analytics_router,
        health_router,
        metrics_router,
        admin_router,
        dashboard_router,
        report_router,
        query_router,
        export_router,
    )
    
    app.include_router(health_router, prefix="/health", tags=["Health"])
    app.include_router(metrics_router, prefix="/metrics", tags=["Metrics"])
    app.include_router(admin_router, prefix="/admin", tags=["Admin"])
    app.include_router(dashboard_router, prefix="/api/v1/analytics/dashboards", tags=["Dashboards"])
    app.include_router(report_router, prefix="/api/v1/analytics/reports", tags=["Reports"])
    app.include_router(query_router, prefix="/api/v1/analytics/queries", tags=["Queries"])
    app.include_router(export_router, prefix="/api/v1/analytics/exports", tags=["Exports"])
    app.include_router(analytics_router, prefix="/api/v1/analytics", tags=["Analytics"])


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
        "service": "analytics-dashboard-service",
        "version": settings.app_version,
    }


@health_router.get("/detailed")
async def detailed_health_check():
    """Detailed health check with system information."""
    from shared.utils import get_system_info, get_process_info
    
    return {
        "status": "healthy",
        "timestamp": get_timestamp(),
        "service": "analytics-dashboard-service",
        "version": settings.app_version,
        "system": get_system_info(),
        "process": get_process_info(),
        "dependencies": {
            "database": await monitor.check_database_health(),
            "redis": await monitor.check_redis_health(),
            "query_engines": await monitor.check_query_engines_health(),
        },
    }


@health_router.get("/ready")
async def readiness_check():
    """Readiness check endpoint."""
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
    """Liveness check endpoint."""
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
    """Get application metrics."""
    return await monitor.get_metrics()


@metrics_router.get("/analytics")
async def get_analytics_metrics():
    """Get analytics-specific metrics."""
    return await monitor.get_analytics_metrics()


@metrics_router.get("/dashboards")
async def get_dashboard_metrics():
    """Get dashboard metrics."""
    return await monitor.get_dashboard_metrics()


@metrics_router.get("/reports")
async def get_report_metrics():
    """Get report metrics."""
    return await monitor.get_report_metrics()


# Admin endpoints
admin_router = APIRouter()


@admin_router.get("/status")
async def get_admin_status():
    """Get admin status information."""
    return {
        "status": "operational",
        "timestamp": get_timestamp(),
        "service": "analytics-dashboard-service",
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
    """Get admin configuration (sensitive data redacted)."""
    config = analytics_config.dict()
    
    # Redact sensitive information
    sensitive_keys = ["password", "secret", "key", "token"]
    for key in list(config.keys()):
        if any(sensitive in key.lower() for sensitive in sensitive_keys):
            config[key] = "********"
    
    return config


@admin_router.post("/reload")
async def reload_config():
    """Reload configuration."""
    await monitor.reload_config()
    
    return {
        "status": "success",
        "message": "Configuration reloaded successfully",
        "timestamp": get_timestamp(),
    }


@admin_router.post("/shutdown")
async def shutdown_service():
    """Shutdown the service gracefully."""
    logger(level="WARNING", message="Shutdown requested via admin endpoint")
    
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
        "services.analytics.app:app",
        host=settings.app_host,
        port=settings.app_port + 2,  # Use different port from other services
        reload=settings.app_debug,
        log_level=settings.log_level.lower(),
        access_log=True,
    )
