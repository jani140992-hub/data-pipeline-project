"""
API routes for the Data Ingestion Service.
This module defines all the API endpoints for the ingestion service.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Path, Body, status, UploadFile, File, Form
from fastapi.responses import JSONResponse, StreamingResponse
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import asyncio
import io
import csv
import json

from .models import (
    DataSource,
    IngestionJob,
    DataRecord,
    IngestionConfig,
    ValidationResult,
    IngestionStatus,
    DataSourceType,
    DataFormat,
    CreateDataSourceRequest,
    UpdateDataSourceRequest,
    CreateIngestionJobRequest,
    UpdateIngestionJobRequest,
    IngestDataRequest,
    IngestDataResponse,
    DataSourceResponse,
    IngestionJobResponse,
    JobListResponse,
    DataSourceListResponse,
    MetricsResponse,
    PaginationParams,
    SearchParams,
    ExportRequest,
    ExportResponse,
    IngestionStatistics,
    DataSourceStatistics,
    ErrorResponse,
    SuccessResponse,
)
from .processors import DataProcessor, JSONProcessor, CSVProcessor, XMLProcessor
from .validators import DataValidator, SchemaValidator
from .ingestors import DataIngestor, APIIngestor, FileIngestor
from .monitoring import IngestionMonitor
from .config import get_ingestion_config
from shared.utils import logger, generate_id, get_timestamp, measure_time

# Create routers
ingestion_router = APIRouter()
health_router = APIRouter()
metrics_router = APIRouter()
admin_router = APIRouter()

# Initialize components
monitor = IngestionMonitor()
config = get_ingestion_config()

# In-memory storage (in production, use a real database)
data_sources: Dict[str, DataSource] = {}
ingestion_jobs: Dict[str, IngestionJob] = {}
data_records: Dict[str, List[DataRecord]] = {}


# Health check endpoints
@health_router.get("/")
async def health_check():
    """Basic health check."""
    return {
        "status": "healthy",
        "timestamp": get_timestamp(),
        "service": "data-ingestion-service",
    }


@health_router.get("/detailed")
async def detailed_health_check():
    """Detailed health check with system information."""
    from shared.utils import get_system_info, get_process_info
    
    return {
        "status": "healthy",
        "timestamp": get_timestamp(),
        "service": "data-ingestion-service",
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


@metrics_router.get("/ingestion")
async def get_ingestion_metrics():
    """Get ingestion-specific metrics."""
    return await monitor.get_ingestion_metrics()


@metrics_router.get("/statistics")
async def get_statistics(
    period: str = Query("24h", description="Time period for statistics"),
    source_id: Optional[str] = Query(None, description="Filter by source ID"),
) -> IngestionStatistics:
    """Get ingestion statistics."""
    # Calculate statistics based on period
    now = datetime.utcnow()
    if period == "24h":
        start_time = now - timedelta(hours=24)
    elif period == "7d":
        start_time = now - timedelta(days=7)
    elif period == "30d":
        start_time = now - timedelta(days=30)
    else:
        start_time = now - timedelta(hours=24)
    
    # Filter jobs by period and source
    filtered_jobs = [
        job for job in ingestion_jobs.values()
        if job.created_at >= start_time
        and (source_id is None or job.config.source_id == source_id)
    ]
    
    # Calculate statistics
    total_jobs = len(filtered_jobs)
    active_jobs = len([j for j in filtered_jobs if j.status == IngestionStatus.RUNNING])
    completed_jobs = len([j for j in filtered_jobs if j.status == IngestionStatus.COMPLETED])
    failed_jobs = len([j for j in filtered_jobs if j.status == IngestionStatus.FAILED])
    
    total_records = sum(j.records_processed for j in filtered_jobs)
    total_bytes = sum(j.bytes_processed for j in filtered_jobs)
    
    avg_time = 0.0
    completed_with_time = [j for j in filtered_jobs if j.duration is not None]
    if completed_with_time:
        avg_time = sum(j.duration for j in completed_with_time) / len(completed_with_time)
    
    success_rate = 0.0
    if total_jobs > 0:
        success_rate = (completed_jobs / total_jobs) * 100
    
    return IngestionStatistics(
        total_jobs=total_jobs,
        active_jobs=active_jobs,
        completed_jobs=completed_jobs,
        failed_jobs=failed_jobs,
        total_records_processed=total_records,
        total_bytes_processed=total_bytes,
        average_processing_time=avg_time,
        success_rate=success_rate,
        period_start=start_time,
        period_end=now,
    )


# Data source endpoints
@ingestion_router.post("/sources", response_model=DataSourceResponse, status_code=status.HTTP_201_CREATED)
async def create_data_source(request: CreateDataSourceRequest) -> DataSourceResponse:
    """Create a new data source."""
    try:
        # Validate source configuration
        validator = DataValidator()
        validation_result = await validator.validate_source_config(request.config)
        
        if not validation_result.is_valid:
            return DataSourceResponse(
                success=False,
                data_source=None,
                message=f"Invalid source configuration: {', '.join(validation_result.errors)}",
                validation_result=validation_result,
            )
        
        # Create data source
        source_id = generate_id(prefix="src")
        data_source = DataSource(
            id=source_id,
            name=request.name,
            description=request.description,
            source_type=request.source_type,
            config=request.config,
            format=request.format,
            schema=request.schema,
            tags=request.tags,
            owner=request.owner,
            department=request.department,
            is_validated=True,
            last_validated=datetime.utcnow(),
        )
        
        # Store data source
        data_sources[source_id] = data_source
        
        logger(
            level="INFO",
            message=f"Created data source: {source_id}",
            extra={"source_id": source_id, "name": request.name}
        )
        
        return DataSourceResponse(
            success=True,
            data_source=data_source,
            message="Data source created successfully",
            validation_result=validation_result,
        )
    
    except Exception as e:
        logger(level="ERROR", message=f"Error creating data source: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create data source: {str(e)}"
        )


@ingestion_router.get("/sources", response_model=DataSourceListResponse)
async def list_data_sources(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    source_type: Optional[DataSourceType] = None,
    is_active: Optional[bool] = None,
    search: Optional[str] = None,
) -> DataSourceListResponse:
    """List all data sources with pagination and filtering."""
    try:
        # Filter sources
        filtered_sources = list(data_sources.values())
        
        if source_type:
            filtered_sources = [s for s in filtered_sources if s.source_type == source_type]
        
        if is_active is not None:
            filtered_sources = [s for s in filtered_sources if s.is_active == is_active]
        
        if search:
            search_lower = search.lower()
            filtered_sources = [
                s for s in filtered_sources
                if search_lower in s.name.lower()
                or (s.description and search_lower in s.description.lower())
                or any(search_lower in tag.lower() for tag in s.tags)
            ]
        
        # Sort by created_at descending
        filtered_sources.sort(key=lambda x: x.created_at, reverse=True)
        
        # Paginate
        total = len(filtered_sources)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_sources = filtered_sources[start_idx:end_idx]
        
        return DataSourceListResponse(
            success=True,
            data_sources=paginated_sources,
            total=total,
            page=page,
            page_size=page_size,
            has_more=end_idx < total,
        )
    
    except Exception as e:
        logger(level="ERROR", message=f"Error listing data sources: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list data sources: {str(e)}"
        )


@ingestion_router.get("/sources/{source_id}", response_model=DataSourceResponse)
async def get_data_source(source_id: str = Path(..., description="Data source ID")) -> DataSourceResponse:
    """Get a specific data source by ID."""
    try:
        if source_id not in data_sources:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Data source not found: {source_id}"
            )
        
        return DataSourceResponse(
            success=True,
            data_source=data_sources[source_id],
            message="Data source retrieved successfully",
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error getting data source: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get data source: {str(e)}"
        )


@ingestion_router.put("/sources/{source_id}", response_model=DataSourceResponse)
async def update_data_source(
    source_id: str = Path(..., description="Data source ID"),
    request: UpdateDataSourceRequest = Body(...),
) -> DataSourceResponse:
    """Update an existing data source."""
    try:
        if source_id not in data_sources:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Data source not found: {source_id}"
            )
        
        # Update data source
        source = data_sources[source_id]
        
        if request.name is not None:
            source.name = request.name
        if request.description is not None:
            source.description = request.description
        if request.config is not None:
            source.config = request.config
        if request.format is not None:
            source.format = request.format
        if request.schema is not None:
            source.schema = request.schema
        if request.is_active is not None:
            source.is_active = request.is_active
        if request.tags is not None:
            source.tags = request.tags
        if request.owner is not None:
            source.owner = request.owner
        if request.department is not None:
            source.department = request.department
        
        source.updated_at = datetime.utcnow()
        
        logger(
            level="INFO",
            message=f"Updated data source: {source_id}",
            extra={"source_id": source_id}
        )
        
        return DataSourceResponse(
            success=True,
            data_source=source,
            message="Data source updated successfully",
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error updating data source: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update data source: {str(e)}"
        )


@ingestion_router.delete("/sources/{source_id}", response_model=SuccessResponse)
async def delete_data_source(source_id: str = Path(..., description="Data source ID")) -> SuccessResponse:
    """Delete a data source."""
    try:
        if source_id not in data_sources:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Data source not found: {source_id}"
            )
        
        # Check if source is being used by any active jobs
        active_jobs = [
            job for job in ingestion_jobs.values()
            if job.config.source_id == source_id and job.status == IngestionStatus.RUNNING
        ]
        
        if active_jobs:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot delete data source with {len(active_jobs)} active job(s)"
            )
        
        # Delete data source
        del data_sources[source_id]
        
        logger(
            level="INFO",
            message=f"Deleted data source: {source_id}",
            extra={"source_id": source_id}
        )
        
        return SuccessResponse(
            success=True,
            message="Data source deleted successfully",
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error deleting data source: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete data source: {str(e)}"
        )


@ingestion_router.post("/sources/{source_id}/validate", response_model=DataSourceResponse)
async def validate_data_source(source_id: str = Path(..., description="Data source ID")) -> DataSourceResponse:
    """Validate a data source configuration."""
    try:
        if source_id not in data_sources:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Data source not found: {source_id}"
            )
        
        source = data_sources[source_id]
        
        # Validate source configuration
        validator = DataValidator()
        validation_result = await validator.validate_source_config(source.config)
        
        # Update source validation status
        source.is_validated = validation_result.is_valid
        source.last_validated = datetime.utcnow()
        source.updated_at = datetime.utcnow()
        
        logger(
            level="INFO",
            message=f"Validated data source: {source_id}, valid: {validation_result.is_valid}",
            extra={"source_id": source_id, "is_valid": validation_result.is_valid}
        )
        
        return DataSourceResponse(
            success=validation_result.is_valid,
            data_source=source,
            message="Data source validation completed",
            validation_result=validation_result,
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error validating data source: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to validate data source: {str(e)}"
        )


# Ingestion job endpoints
@ingestion_router.post("/jobs", response_model=IngestionJobResponse, status_code=status.HTTP_201_CREATED)
async def create_ingestion_job(request: CreateIngestionJobRequest) -> IngestionJobResponse:
    """Create a new ingestion job."""
    try:
        # Validate source exists
        if request.config.source_id not in data_sources:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Data source not found: {request.config.source_id}"
            )
        
        # Create ingestion job
        job_id = generate_id(prefix="job")
        job = IngestionJob(
            id=job_id,
            name=request.name,
            description=request.description,
            config=request.config,
            tags=request.tags,
            created_by=request.created_by,
            assigned_to=request.assigned_to,
        )
        
        # Store job
        ingestion_jobs[job_id] = job
        
        logger(
            level="INFO",
            message=f"Created ingestion job: {job_id}",
            extra={"job_id": job_id, "name": request.name, "source_id": request.config.source_id}
        )
        
        return IngestionJobResponse(
            success=True,
            job=job,
            message="Ingestion job created successfully",
            can_start=True,
            can_stop=False,
            can_pause=False,
            can_resume=False,
            can_retry=False,
            can_cancel=True,
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error creating ingestion job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create ingestion job: {str(e)}"
        )


@ingestion_router.get("/jobs", response_model=JobListResponse)
async def list_ingestion_jobs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[IngestionStatus] = None,
    source_id: Optional[str] = None,
    search: Optional[str] = None,
) -> JobListResponse:
    """List all ingestion jobs with pagination and filtering."""
    try:
        # Filter jobs
        filtered_jobs = list(ingestion_jobs.values())
        
        if status:
            filtered_jobs = [j for j in filtered_jobs if j.status == status]
        
        if source_id:
            filtered_jobs = [j for j in filtered_jobs if j.config.source_id == source_id]
        
        if search:
            search_lower = search.lower()
            filtered_jobs = [
                j for j in filtered_jobs
                if search_lower in j.name.lower()
                or (j.description and search_lower in j.description.lower())
                or any(search_lower in tag.lower() for tag in j.tags)
            ]
        
        # Sort by created_at descending
        filtered_jobs.sort(key=lambda x: x.created_at, reverse=True)
        
        # Paginate
        total = len(filtered_jobs)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_jobs = filtered_jobs[start_idx:end_idx]
        
        return JobListResponse(
            success=True,
            jobs=paginated_jobs,
            total=total,
            page=page,
            page_size=page_size,
            has_more=end_idx < total,
        )
    
    except Exception as e:
        logger(level="ERROR", message=f"Error listing ingestion jobs: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list ingestion jobs: {str(e)}"
        )


@ingestion_router.get("/jobs/{job_id}", response_model=IngestionJobResponse)
async def get_ingestion_job(job_id: str = Path(..., description="Ingestion job ID")) -> IngestionJobResponse:
    """Get a specific ingestion job by ID."""
    try:
        if job_id not in ingestion_jobs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ingestion job not found: {job_id}"
            )
        
        job = ingestion_jobs[job_id]
        
        return IngestionJobResponse(
            success=True,
            job=job,
            message="Ingestion job retrieved successfully",
            can_start=job.status in [IngestionStatus.PENDING, IngestionStatus.FAILED, IngestionStatus.CANCELLED],
            can_stop=job.status == IngestionStatus.RUNNING,
            can_pause=job.status == IngestionStatus.RUNNING,
            can_resume=job.status == IngestionStatus.PAUSED,
            can_retry=job.status == IngestionStatus.FAILED,
            can_cancel=job.status in [IngestionStatus.PENDING, IngestionStatus.RUNNING, IngestionStatus.RETRYING],
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error getting ingestion job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get ingestion job: {str(e)}"
        )


@ingestion_router.put("/jobs/{job_id}", response_model=IngestionJobResponse)
async def update_ingestion_job(
    job_id: str = Path(..., description="Ingestion job ID"),
    request: UpdateIngestionJobRequest = Body(...),
) -> IngestionJobResponse:
    """Update an existing ingestion job."""
    try:
        if job_id not in ingestion_jobs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ingestion job not found: {job_id}"
            )
        
        job = ingestion_jobs[job_id]
        
        # Only allow updates for non-running jobs
        if job.status == IngestionStatus.RUNNING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot update running job"
            )
        
        # Update job
        if request.name is not None:
            job.name = request.name
        if request.description is not None:
            job.description = request.description
        if request.config is not None:
            job.config = request.config
        if request.tags is not None:
            job.tags = request.tags
        if request.assigned_to is not None:
            job.assigned_to = request.assigned_to
        
        job.updated_at = datetime.utcnow()
        
        logger(
            level="INFO",
            message=f"Updated ingestion job: {job_id}",
            extra={"job_id": job_id}
        )
        
        return IngestionJobResponse(
            success=True,
            job=job,
            message="Ingestion job updated successfully",
            can_start=job.status in [IngestionStatus.PENDING, IngestionStatus.FAILED, IngestionStatus.CANCELLED],
            can_stop=False,
            can_pause=False,
            can_resume=False,
            can_retry=job.status == IngestionStatus.FAILED,
            can_cancel=job.status == IngestionStatus.PENDING,
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error updating ingestion job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update ingestion job: {str(e)}"
        )


@ingestion_router.post("/jobs/{job_id}/start", response_model=IngestionJobResponse)
async def start_ingestion_job(job_id: str = Path(..., description="Ingestion job ID")) -> IngestionJobResponse:
    """Start an ingestion job."""
    try:
        if job_id not in ingestion_jobs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ingestion job not found: {job_id}"
            )
        
        job = ingestion_jobs[job_id]
        
        # Check if job can be started
        if job.status not in [IngestionStatus.PENDING, IngestionStatus.FAILED, IngestionStatus.CANCELLED]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot start job with status: {job.status}"
            )
        
        # Update job status
        job.status = IngestionStatus.RUNNING
        job.started_at = datetime.utcnow()
        job.updated_at = datetime.utcnow()
        
        # Start job processing in background
        asyncio.create_task(process_ingestion_job(job_id))
        
        logger(
            level="INFO",
            message=f"Started ingestion job: {job_id}",
            extra={"job_id": job_id}
        )
        
        return IngestionJobResponse(
            success=True,
            job=job,
            message="Ingestion job started successfully",
            can_start=False,
            can_stop=True,
            can_pause=True,
            can_resume=False,
            can_retry=False,
            can_cancel=True,
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error starting ingestion job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start ingestion job: {str(e)}"
        )


@ingestion_router.post("/jobs/{job_id}/stop", response_model=IngestionJobResponse)
async def stop_ingestion_job(job_id: str = Path(..., description="Ingestion job ID")) -> IngestionJobResponse:
    """Stop a running ingestion job."""
    try:
        if job_id not in ingestion_jobs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ingestion job not found: {job_id}"
            )
        
        job = ingestion_jobs[job_id]
        
        # Check if job can be stopped
        if job.status != IngestionStatus.RUNNING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot stop job with status: {job.status}"
            )
        
        # Update job status
        job.status = IngestionStatus.CANCELLED
        job.updated_at = datetime.utcnow()
        
        logger(
            level="INFO",
            message=f"Stopped ingestion job: {job_id}",
            extra={"job_id": job_id}
        )
        
        return IngestionJobResponse(
            success=True,
            job=job,
            message="Ingestion job stopped successfully",
            can_start=True,
            can_stop=False,
            can_pause=False,
            can_resume=False,
            can_retry=True,
            can_cancel=False,
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error stopping ingestion job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to stop ingestion job: {str(e)}"
        )


@ingestion_router.post("/jobs/{job_id}/pause", response_model=IngestionJobResponse)
async def pause_ingestion_job(job_id: str = Path(..., description="Ingestion job ID")) -> IngestionJobResponse:
    """Pause a running ingestion job."""
    try:
        if job_id not in ingestion_jobs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ingestion job not found: {job_id}"
            )
        
        job = ingestion_jobs[job_id]
        
        # Check if job can be paused
        if job.status != IngestionStatus.RUNNING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot pause job with status: {job.status}"
            )
        
        # Update job status
        job.status = IngestionStatus.PAUSED
        job.updated_at = datetime.utcnow()
        
        logger(
            level="INFO",
            message=f"Paused ingestion job: {job_id}",
            extra={"job_id": job_id}
        )
        
        return IngestionJobResponse(
            success=True,
            job=job,
            message="Ingestion job paused successfully",
            can_start=False,
            can_stop=False,
            can_pause=False,
            can_resume=True,
            can_retry=False,
            can_cancel=True,
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error pausing ingestion job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to pause ingestion job: {str(e)}"
        )


@ingestion_router.post("/jobs/{job_id}/resume", response_model=IngestionJobResponse)
async def resume_ingestion_job(job_id: str = Path(..., description="Ingestion job ID")) -> IngestionJobResponse:
    """Resume a paused ingestion job."""
    try:
        if job_id not in ingestion_jobs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ingestion job not found: {job_id}"
            )
        
        job = ingestion_jobs[job_id]
        
        # Check if job can be resumed
        if job.status != IngestionStatus.PAUSED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot resume job with status: {job.status}"
            )
        
        # Update job status
        job.status = IngestionStatus.RUNNING
        job.updated_at = datetime.utcnow()
        
        # Resume job processing in background
        asyncio.create_task(process_ingestion_job(job_id))
        
        logger(
            level="INFO",
            message=f"Resumed ingestion job: {job_id}",
            extra={"job_id": job_id}
        )
        
        return IngestionJobResponse(
            success=True,
            job=job,
            message="Ingestion job resumed successfully",
            can_start=False,
            can_stop=True,
            can_pause=True,
            can_resume=False,
            can_retry=False,
            can_cancel=True,
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error resuming ingestion job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to resume ingestion job: {str(e)}"
        )


@ingestion_router.post("/jobs/{job_id}/retry", response_model=IngestionJobResponse)
async def retry_ingestion_job(job_id: str = Path(..., description="Ingestion job ID")) -> IngestionJobResponse:
    """Retry a failed ingestion job."""
    try:
        if job_id not in ingestion_jobs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ingestion job not found: {job_id}"
            )
        
        job = ingestion_jobs[job_id]
        
        # Check if job can be retried
        if job.status != IngestionStatus.FAILED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot retry job with status: {job.status}"
            )
        
        # Check retry limit
        if job.retry_count >= job.config.max_retries:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Job has reached maximum retry limit ({job.config.max_retries})"
            )
        
        # Update job for retry
        job.status = IngestionStatus.RETRYING
        job.retry_count += 1
        job.last_retry_at = datetime.utcnow()
        job.updated_at = datetime.utcnow()
        
        # Start retry processing in background
        asyncio.create_task(process_ingestion_job(job_id))
        
        logger(
            level="INFO",
            message=f"Retrying ingestion job: {job_id} (attempt {job.retry_count})",
            extra={"job_id": job_id, "retry_count": job.retry_count}
        )
        
        return IngestionJobResponse(
            success=True,
            job=job,
            message="Ingestion job retry started successfully",
            can_start=False,
            can_stop=True,
            can_pause=True,
            can_resume=False,
            can_retry=False,
            can_cancel=True,
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error retrying ingestion job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retry ingestion job: {str(e)}"
        )


@ingestion_router.delete("/jobs/{job_id}", response_model=SuccessResponse)
async def delete_ingestion_job(job_id: str = Path(..., description="Ingestion job ID")) -> SuccessResponse:
    """Delete an ingestion job."""
    try:
        if job_id not in ingestion_jobs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ingestion job not found: {job_id}"
            )
        
        job = ingestion_jobs[job_id]
        
        # Check if job is running
        if job.status == IngestionStatus.RUNNING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete running job"
            )
        
        # Delete job
        del ingestion_jobs[job_id]
        
        # Delete associated records
        if job_id in data_records:
            del data_records[job_id]
        
        logger(
            level="INFO",
            message=f"Deleted ingestion job: {job_id}",
            extra={"job_id": job_id}
        )
        
        return SuccessResponse(
            success=True,
            message="Ingestion job deleted successfully",
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error deleting ingestion job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete ingestion job: {str(e)}"
        )


# Direct data ingestion endpoints
@ingestion_router.post("/ingest", response_model=IngestDataResponse)
async def ingest_data(request: IngestDataRequest) -> IngestDataResponse:
    """Ingest data directly without creating a job."""
    try:
        # Validate source exists
        if request.source_id not in data_sources:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Data source not found: {request.source_id}"
            )
        
        source = data_sources[request.source_id]
        
        # Create a temporary job for tracking
        job_id = generate_id(prefix="temp")
        job = IngestionJob(
            id=job_id,
            name=f"Direct ingestion from {source.name}",
            config=IngestionConfig(source_id=request.source_id),
            status=IngestionStatus.RUNNING,
            started_at=datetime.utcnow(),
        )
        ingestion_jobs[job_id] = job
        
        # Process data based on format
        processor = get_processor(request.format)
        start_time = datetime.utcnow()
        
        try:
            # Parse and validate data
            parsed_data = await processor.parse(request.data)
            
            if request.validation_enabled:
                validator = DataValidator()
                validation_result = await validator.validate_data(parsed_data, source.schema)
            else:
                validation_result = ValidationResult(is_valid=True, status=ValidationStatus.VALID)
            
            # Count records
            if isinstance(parsed_data, list):
                records_count = len(parsed_data)
            else:
                records_count = 1
                parsed_data = [parsed_data]
            
            # Store records
            if job_id not in data_records:
                data_records[job_id] = []
            
            for record_data in parsed_data:
                record = DataRecord(
                    job_id=job_id,
                    source_id=request.source_id,
                    data=record_data,
                    validation_status=validation_result.status,
                    validation_errors=validation_result.errors if not validation_result.is_valid else [],
                    processing_status=ProcessingStatus.COMPLETED if validation_result.is_valid else ProcessingStatus.FAILED,
                    processed_at=datetime.utcnow(),
                )
                data_records[job_id].append(record)
            
            # Update job
            job.records_processed = records_count
            job.records_total = records_count
            job.status = IngestionStatus.COMPLETED if validation_result.is_valid else IngestionStatus.FAILED
            job.completed_at = datetime.utcnow()
            job.updated_at = datetime.utcnow()
            
            processing_time = (datetime.utcnow() - start_time).total_seconds()
            
            logger(
                level="INFO",
                message=f"Direct ingestion completed: {records_count} records",
                extra={"job_id": job_id, "source_id": request.source_id, "records": records_count}
            )
            
            return IngestDataResponse(
                job_id=job_id,
                status=job.status,
                records_received=records_count,
                records_accepted=records_count if validation_result.is_valid else 0,
                records_rejected=0 if validation_result.is_valid else records_count,
                validation_result=validation_result,
                processing_time=processing_time,
                message="Data ingested successfully" if validation_result.is_valid else "Data validation failed",
            )
        
        except Exception as e:
            # Update job with error
            job.status = IngestionStatus.FAILED
            job.error_message = str(e)
            job.completed_at = datetime.utcnow()
            job.updated_at = datetime.utcnow()
            
            logger(level="ERROR", message=f"Direct ingestion failed: {str(e)}", extra={"job_id": job_id})
            
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to ingest data: {str(e)}"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error in direct ingestion: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to ingest data: {str(e)}"
        )


@ingestion_router.post("/ingest/file")
async def ingest_file(
    file: UploadFile = File(...),
    source_id: str = Form(...),
    format: DataFormat = Form(DataFormat.CSV),
    validation_enabled: bool = Form(True),
):
    """Ingest data from a file upload."""
    try:
        # Validate source exists
        if source_id not in data_sources:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Data source not found: {source_id}"
            )
        
        # Read file content
        content = await file.read()
        
        # Create ingestion request
        request = IngestDataRequest(
            source_id=source_id,
            data=content,
            format=format,
            validation_enabled=validation_enabled,
        )
        
        # Process ingestion
        return await ingest_data(request)
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error ingesting file: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to ingest file: {str(e)}"
        )


# Helper functions
def get_processor(data_format: DataFormat) -> DataProcessor:
    """Get the appropriate processor for the data format."""
    processors = {
        DataFormat.JSON: JSONProcessor(),
        DataFormat.CSV: CSVProcessor(),
        DataFormat.XML: XMLProcessor(),
    }
    
    if data_format not in processors:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported data format: {data_format}"
        )
    
    return processors[data_format]


async def process_ingestion_job(job_id: str) -> None:
    """Process an ingestion job in the background."""
    try:
        if job_id not in ingestion_jobs:
            logger(level="ERROR", message=f"Job not found: {job_id}")
            return
        
        job = ingestion_jobs[job_id]
        source = data_sources.get(job.config.source_id)
        
        if not source:
            job.status = IngestionStatus.FAILED
            job.error_message = f"Data source not found: {job.config.source_id}"
            job.completed_at = datetime.utcnow()
            job.updated_at = datetime.utcnow()
            return
        
        # Update job status
        job.status = IngestionStatus.VALIDATING
        job.updated_at = datetime.utcnow()
        
        # Simulate processing (in production, this would connect to actual data source)
        await asyncio.sleep(2)
        
        job.status = IngestionStatus.PROCESSING
        job.progress = 25.0
        job.updated_at = datetime.utcnow()
        
        await asyncio.sleep(2)
        
        job.progress = 50.0
        job.records_processed = 100
        job.updated_at = datetime.utcnow()
        
        await asyncio.sleep(2)
        
        job.progress = 75.0
        job.records_processed = 200
        job.updated_at = datetime.utcnow()
        
        await asyncio.sleep(2)
        
        # Complete job
        job.status = IngestionStatus.COMPLETED
        job.progress = 100.0
        job.records_processed = 300
        job.records_total = 300
        job.bytes_processed = 102400
        job.completed_at = datetime.utcnow()
        job.updated_at = datetime.utcnow()
        
        logger(
            level="INFO",
            message=f"Completed ingestion job: {job_id}",
            extra={"job_id": job_id, "records_processed": job.records_processed}
        )
    
    except Exception as e:
        if job_id in ingestion_jobs:
            job = ingestion_jobs[job_id]
            job.status = IngestionStatus.FAILED
            job.error_message = str(e)
            job.completed_at = datetime.utcnow()
            job.updated_at = datetime.utcnow()
        
        logger(level="ERROR", message=f"Error processing job {job_id}: {str(e)}")


# Export all routers
__all__ = [
    "ingestion_router",
    "health_router",
    "metrics_router",
    "admin_router",
]
