"""
API routes for the Analytics Dashboard Service.
This module defines all the API endpoints for the analytics service.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Path, Body, status
from fastapi.responses import JSONResponse, StreamingResponse
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import asyncio

from .models import (
    Dashboard,
    Widget,
    Report,
    AnalyticsQuery,
    QueryResult,
    Alert,
    KPI,
    CreateDashboardRequest,
    UpdateDashboardRequest,
    CreateReportRequest,
    ExecuteQueryRequest,
    CreateAlertRequest,
    ExportRequest,
    ExportResult,
    ErrorResponse,
    SuccessResponse,
)
from .monitoring import AnalyticsMonitor
from .config import get_analytics_config
from shared.utils import logger, generate_id, get_timestamp, measure_time

# Create routers
analytics_router = APIRouter()
dashboard_router = APIRouter()
report_router = APIRouter()
query_router = APIRouter()
export_router = APIRouter()
health_router = APIRouter()
metrics_router = APIRouter()
admin_router = APIRouter()

# Initialize components
monitor = AnalyticsMonitor()
config = get_analytics_config()

# In-memory storage (in production, use a real database)
dashboards: Dict[str, Dashboard] = {}
reports: Dict[str, Report] = {}
queries: Dict[str, AnalyticsQuery] = {}
alerts: Dict[str, Alert] = {}


# Health check endpoints
@health_router.get("/")
async def health_check():
    """Basic health check."""
    return {
        "status": "healthy",
        "timestamp": get_timestamp(),
        "service": "analytics-dashboard-service",
    }


@health_router.get("/detailed")
async def detailed_health_check():
    """Detailed health check with system information."""
    from shared.utils import get_system_info, get_process_info
    
    return {
        "status": "healthy",
        "timestamp": get_timestamp(),
        "service": "analytics-dashboard-service",
        "system": get_system_info(),
        "process": get_process_info(),
        "dependencies": {
            "database": await monitor.check_database_health(),
            "redis": await monitor.check_redis_health(),
        },
    }


# Metrics endpoints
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


# Dashboard endpoints
@dashboard_router.post("/", response_model=SuccessResponse, status_code=status.HTTP_201_CREATED)
async def create_dashboard(request: CreateDashboardRequest) -> SuccessResponse:
    """Create a new dashboard."""
    try:
        dashboard_id = generate_id(prefix="dash")
        dashboard = Dashboard(
            id=dashboard_id,
            name=request.name,
            description=request.description,
            config=request.config,
            widgets=request.widgets,
            tags=request.tags,
            owner=request.owner,
            category=request.category,
        )
        
        dashboards[dashboard_id] = dashboard
        
        logger(
            level="INFO",
            message=f"Created dashboard: {dashboard_id}",
            extra={"dashboard_id": dashboard_id, "name": request.name}
        )
        
        return SuccessResponse(
            success=True,
            message="Dashboard created successfully",
            data={"dashboard_id": dashboard_id, "dashboard": dashboard},
        )
    
    except Exception as e:
        logger(level="ERROR", message=f"Error creating dashboard: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create dashboard: {str(e)}"
        )


@dashboard_router.get("/", response_model=Dict[str, Any])
async def list_dashboards(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    category: Optional[str] = None,
) -> Dict[str, Any]:
    """List all dashboards with pagination and filtering."""
    try:
        filtered_dashboards = list(dashboards.values())
        
        if search:
            search_lower = search.lower()
            filtered_dashboards = [
                d for d in filtered_dashboards
                if search_lower in d.name.lower()
                or (d.description and search_lower in d.description.lower())
                or any(search_lower in tag.lower() for tag in d.tags)
            ]
        
        if category:
            filtered_dashboards = [d for d in filtered_dashboards if d.category == category]
        
        # Sort by created_at descending
        filtered_dashboards.sort(key=lambda x: x.created_at, reverse=True)
        
        # Paginate
        total = len(filtered_dashboards)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_dashboards = filtered_dashboards[start_idx:end_idx]
        
        return {
            "success": True,
            "dashboards": paginated_dashboards,
            "total": total,
            "page": page,
            "page_size": page_size,
            "has_more": end_idx < total,
        }
    
    except Exception as e:
        logger(level="ERROR", message=f"Error listing dashboards: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list dashboards: {str(e)}"
        )


@dashboard_router.get("/{dashboard_id}", response_model=SuccessResponse)
async def get_dashboard(dashboard_id: str = Path(..., description="Dashboard ID")) -> SuccessResponse:
    """Get a specific dashboard by ID."""
    try:
        if dashboard_id not in dashboards:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Dashboard not found: {dashboard_id}"
            )
        
        dashboard = dashboards[dashboard_id]
        dashboard.view_count += 1
        dashboard.last_viewed = datetime.utcnow()
        
        return SuccessResponse(
            success=True,
            message="Dashboard retrieved successfully",
            data={"dashboard": dashboard},
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error getting dashboard: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get dashboard: {str(e)}"
        )


@dashboard_router.put("/{dashboard_id}", response_model=SuccessResponse)
async def update_dashboard(
    dashboard_id: str = Path(..., description="Dashboard ID"),
    request: UpdateDashboardRequest = Body(...),
) -> SuccessResponse:
    """Update an existing dashboard."""
    try:
        if dashboard_id not in dashboards:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Dashboard not found: {dashboard_id}"
            )
        
        dashboard = dashboards[dashboard_id]
        
        if request.name is not None:
            dashboard.name = request.name
        if request.description is not None:
            dashboard.description = request.description
        if request.config is not None:
            dashboard.config = request.config
        if request.widgets is not None:
            dashboard.widgets = request.widgets
        if request.tags is not None:
            dashboard.tags = request.tags
        if request.category is not None:
            dashboard.category = request.category
        
        dashboard.updated_at = datetime.utcnow()
        
        logger(
            level="INFO",
            message=f"Updated dashboard: {dashboard_id}",
            extra={"dashboard_id": dashboard_id}
        )
        
        return SuccessResponse(
            success=True,
            message="Dashboard updated successfully",
            data={"dashboard": dashboard},
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error updating dashboard: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update dashboard: {str(e)}"
        )


@dashboard_router.delete("/{dashboard_id}", response_model=SuccessResponse)
async def delete_dashboard(dashboard_id: str = Path(..., description="Dashboard ID")) -> SuccessResponse:
    """Delete a dashboard."""
    try:
        if dashboard_id not in dashboards:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Dashboard not found: {dashboard_id}"
            )
        
        del dashboards[dashboard_id]
        
        logger(
            level="INFO",
            message=f"Deleted dashboard: {dashboard_id}",
            extra={"dashboard_id": dashboard_id}
        )
        
        return SuccessResponse(
            success=True,
            message="Dashboard deleted successfully",
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error deleting dashboard: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete dashboard: {str(e)}"
        )


# Report endpoints
@report_router.post("/", response_model=SuccessResponse, status_code=status.HTTP_201_CREATED)
async def create_report(request: CreateReportRequest) -> SuccessResponse:
    """Create a new report."""
    try:
        report_id = generate_id(prefix="report")
        report = Report(
            id=report_id,
            name=request.name,
            description=request.description,
            config=request.config,
            schedule=request.schedule,
            recipients=request.recipients,
            tags=request.tags,
            owner=request.owner,
            category=request.category,
        )
        
        reports[report_id] = report
        
        logger(
            level="INFO",
            message=f"Created report: {report_id}",
            extra={"report_id": report_id, "name": request.name}
        )
        
        return SuccessResponse(
            success=True,
            message="Report created successfully",
            data={"report_id": report_id, "report": report},
        )
    
    except Exception as e:
        logger(level="ERROR", message=f"Error creating report: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create report: {str(e)}"
        )


@report_router.get("/", response_model=Dict[str, Any])
async def list_reports(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
) -> Dict[str, Any]:
    """List all reports with pagination and filtering."""
    try:
        filtered_reports = list(reports.values())
        
        if search:
            search_lower = search.lower()
            filtered_reports = [
                r for r in filtered_reports
                if search_lower in r.name.lower()
                or (r.description and search_lower in r.description.lower())
                or any(search_lower in tag.lower() for tag in r.tags)
            ]
        
        # Sort by created_at descending
        filtered_reports.sort(key=lambda x: x.created_at, reverse=True)
        
        # Paginate
        total = len(filtered_reports)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_reports = filtered_reports[start_idx:end_idx]
        
        return {
            "success": True,
            "reports": paginated_reports,
            "total": total,
            "page": page,
            "page_size": page_size,
            "has_more": end_idx < total,
        }
    
    except Exception as e:
        logger(level="ERROR", message=f"Error listing reports: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list reports: {str(e)}"
        )


# Query endpoints
@query_router.post("/execute", response_model=QueryResult)
async def execute_query(request: ExecuteQueryRequest) -> QueryResult:
    """Execute an analytics query."""
    try:
        # Create a temporary query for tracking
        query_id = generate_id(prefix="query")
        query = AnalyticsQuery(
            id=query_id,
            name=f"Ad-hoc query",
            query_string=request.query_string,
            query_type=request.query_type,
            data_source=request.data_source,
            parameters=request.parameters,
            cache_enabled=request.cache_enabled,
            timeout=request.timeout,
        )
        
        queries[query_id] = query
        
        start_time = datetime.utcnow()
        
        # Simulate query execution (in production, this would execute actual query)
        await asyncio.sleep(1)
        
        # Mock result
        result_data = [
            {"metric": "revenue", "value": 100000, "date": "2024-01-01"},
            {"metric": "revenue", "value": 120000, "date": "2024-01-02"},
            {"metric": "revenue", "value": 110000, "date": "2024-01-03"},
        ]
        
        execution_time = (datetime.utcnow() - start_time).total_seconds()
        
        # Update query
        query.last_executed = datetime.utcnow()
        query.execution_count += 1
        query.avg_execution_time = (query.avg_execution_time * (query.execution_count - 1) + execution_time) / query.execution_count
        
        logger(
            level="INFO",
            message=f"Executed query: {query_id}",
            extra={"query_id": query_id, "execution_time": execution_time, "row_count": len(result_data)}
        )
        
        return QueryResult(
            success=True,
            query_id=query_id,
            data=result_data,
            columns=list(result_data[0].keys()) if result_data else [],
            row_count=len(result_data),
            execution_time=execution_time,
            cached=False,
        )
    
    except Exception as e:
        logger(level="ERROR", message=f"Error executing query: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to execute query: {str(e)}"
        )


# Alert endpoints
@analytics_router.post("/alerts", response_model=SuccessResponse, status_code=status.HTTP_201_CREATED)
async def create_alert(request: CreateAlertRequest) -> SuccessResponse:
    """Create a new alert."""
    try:
        alert_id = generate_id(prefix="alert")
        alert = Alert(
            id=alert_id,
            name=request.name,
            description=request.description,
            config=request.config,
            owner=request.owner,
        )
        
        alerts[alert_id] = alert
        
        logger(
            level="INFO",
            message=f"Created alert: {alert_id}",
            extra={"alert_id": alert_id, "name": request.name}
        )
        
        return SuccessResponse(
            success=True,
            message="Alert created successfully",
            data={"alert_id": alert_id, "alert": alert},
        )
    
    except Exception as e:
        logger(level="ERROR", message=f"Error creating alert: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create alert: {str(e)}"
        )


# Export endpoints
@export_router.post("/export", response_model=ExportResult)
async def export_data(request: ExportRequest) -> ExportResult:
    """Export data in specified format."""
    try:
        export_id = generate_id(prefix="export")
        
        # Simulate export process
        await asyncio.sleep(2)
        
        logger(
            level="INFO",
            message=f"Export completed: {export_id}",
            extra={"export_id": export_id, "format": request.config.format}
        )
        
        return ExportResult(
            success=True,
            export_id=export_id,
            format=request.config.format,
            download_url=f"/exports/{export_id}",
            file_size=102400,
            message="Export completed successfully",
        )
    
    except Exception as e:
        logger(level="ERROR", message=f"Error exporting data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to export data: {str(e)}"
        )


# KPI endpoint
@analytics_router.get("/kpi", response_model=Dict[str, Any])
async def get_kpis() -> Dict[str, Any]:
    """Get current KPIs."""
    try:
        kpis = [
            KPI(
                name="Total Revenue",
                value=1500000.0,
                previous_value=1200000.0,
                target=2000000.0,
                unit="USD",
                format="currency",
                trend="up",
                change_percent=25.0,
                change_absolute=300000.0,
                status="good",
            ),
            KPI(
                name="Active Users",
                value=50000,
                previous_value=45000,
                target=60000,
                unit="users",
                format="number",
                trend="up",
                change_percent=11.1,
                change_absolute=5000,
                status="good",
            ),
            KPI(
                name="Conversion Rate",
                value=3.5,
                previous_value=3.2,
                target=4.0,
                unit="%",
                format="percent",
                trend="up",
                change_percent=9.4,
                change_absolute=0.3,
                status="good",
            ),
        ]
        
        return {
            "success": True,
            "kpis": kpis,
            "timestamp": get_timestamp(),
        }
    
    except Exception as e:
        logger(level="ERROR", message=f"Error getting KPIs: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get KPIs: {str(e)}"
        )


# Export all routers
__all__ = [
    "analytics_router",
    "dashboard_router",
    "report_router",
    "query_router",
    "export_router",
    "health_router",
    "metrics_router",
    "admin_router",
]
