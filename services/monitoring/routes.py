"""
API routes for the Monitoring and Logging Service.
This module defines all the API endpoints for the monitoring service.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Path, Body, status
from fastapi.responses import JSONResponse
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import asyncio

from .models import (
    LogEntry,
    LogQuery,
    Metric,
    MetricQuery,
    Alert,
    AlertRule,
    Trace,
    TraceQuery,
    HealthCheck,
    HealthCheckResult,
)
from .monitoring import MonitoringService
from .config import get_monitoring_config
from shared.utils import logger, generate_id, get_timestamp

# Create routers
monitoring_router = APIRouter()
logs_router = APIRouter()
alerts_router = APIRouter()
traces_router = APIRouter()
health_router = APIRouter()
metrics_router = APIRouter()
admin_router = APIRouter()

# Initialize components
monitoring_service = MonitoringService()
config = get_monitoring_config()

# In-memory storage (in production, use a real database)
logs: List[LogEntry] = []
metrics_data: Dict[str, List[Metric]] = {}
alerts: Dict[str, Alert] = {}
traces: Dict[str, Trace] = {}


# Health check endpoints
@health_router.get("/")
async def health_check():
    """Basic health check."""
    return {
        "status": "healthy",
        "timestamp": get_timestamp(),
        "service": "monitoring-logging-service",
    }


@health_router.get("/detailed")
async def detailed_health_check():
    """Detailed health check with system information."""
    from shared.utils import get_system_info, get_process_info
    
    return {
        "status": "healthy",
        "timestamp": get_timestamp(),
        "service": "monitoring-logging-service",
        "system": get_system_info(),
        "process": get_process_info(),
        "dependencies": await monitoring_service.check_dependencies(),
    }


# Metrics endpoints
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


# Logs endpoints
@logs_router.post("/ingest", response_model=Dict[str, Any])
async def ingest_log(log_entry: LogEntry) -> Dict[str, Any]:
    """Ingest a log entry."""
    try:
        logs.append(log_entry)
        
        logger(
            level="INFO",
            message=f"Log ingested: {log_entry.level}",
            extra={"log_id": log_entry.id, "level": log_entry.level}
        )
        
        return {
            "success": True,
            "message": "Log ingested successfully",
            "log_id": log_entry.id,
        }
    
    except Exception as e:
        logger(level="ERROR", message=f"Error ingesting log: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to ingest log: {str(e)}"
        )


@logs_router.get("/query", response_model=Dict[str, Any])
async def query_logs(query: LogQuery) -> Dict[str, Any]:
    """Query logs based on filters."""
    try:
        # Filter logs based on query
        filtered_logs = [
            log for log in logs
            if (not query.level or log.level == query.level)
            and (not query.service or log.service == query.service)
            and (not query.start_time or log.timestamp >= query.start_time)
            and (not query.end_time or log.timestamp <= query.end_time)
        ]
        
        return {
            "success": True,
            "logs": filtered_logs,
            "total": len(filtered_logs),
        }
    
    except Exception as e:
        logger(level="ERROR", message=f"Error querying logs: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to query logs: {str(e)}"
        )


# Alerts endpoints
@alerts_router.post("/rules", response_model=Dict[str, Any])
async def create_alert_rule(rule: AlertRule) -> Dict[str, Any]:
    """Create an alert rule."""
    try:
        rule_id = generate_id(prefix="alert-rule")
        # Store rule (in production, use database)
        
        logger(
            level="INFO",
            message=f"Alert rule created: {rule_id}",
            extra={"rule_id": rule_id, "name": rule.name}
        )
        
        return {
            "success": True,
            "message": "Alert rule created successfully",
            "rule_id": rule_id,
        }
    
    except Exception as e:
        logger(level="ERROR", message=f"Error creating alert rule: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create alert rule: {str(e)}"
        )


# Traces endpoints
@traces_router.post("/spans", response_model=Dict[str, Any])
async def create_span(span: Dict[str, Any]) -> Dict[str, Any]:
    """Create a trace span."""
    try:
        span_id = generate_id(prefix="span")
        # Store span (in production, use database)
        
        logger(
            level="INFO",
            message=f"Trace span created: {span_id}",
            extra={"span_id": span_id}
        )
        
        return {
            "success": True,
            "message": "Trace span created successfully",
            "span_id": span_id,
        }
    
    except Exception as e:
        logger(level="ERROR", message=f"Error creating trace span: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create trace span: {str(e)}"
        )


# Admin endpoints
@admin_router.get("/status")
async def get_admin_status():
    """Get admin status information."""
    return {
        "status": "operational",
        "timestamp": get_timestamp(),
        "service": "monitoring-logging-service",
        "version": "1.0.0",
        "environment": "development",
    }


# Export all routers
__all__ = [
    "monitoring_router",
    "logs_router",
    "alerts_router",
    "traces_router",
    "health_router",
    "metrics_router",
    "admin_router",
]
