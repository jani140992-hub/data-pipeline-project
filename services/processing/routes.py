"""
API routes for the Data Processing Engine.
This module defines all the API endpoints for the processing service.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Path, Body, status, UploadFile, File
from fastapi.responses import JSONResponse, StreamingResponse
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import asyncio
import pandas as pd
import numpy as np

from .models import (
    ProcessingJob,
    ProcessingConfig,
    ProcessingResult,
    ProcessingStatus,
    TransformationType,
    ValidationType,
    EnrichmentType,
    AggregationType,
    JoinType,
    FilterOperator,
    SortOrder,
    TransformationRule,
    ValidationRule,
    EnrichmentConfig,
    AggregationRule,
    JoinConfig,
    FilterRule,
    SortRule,
    MLModelConfig,
    MLModelResult,
    AnomalyDetectionResult,
    TimeSeriesResult,
    DataQualityReport,
    CreateProcessingJobRequest,
    UpdateProcessingJobRequest,
    ProcessDataRequest,
    TransformDataRequest,
    ValidateDataRequest,
    EnrichDataRequest,
    AggregateDataRequest,
    FilterDataRequest,
    SortDataRequest,
    JoinDataRequest,
    MLModelRequest,
    ProcessingJobResponse,
    JobListResponse,
    ErrorResponse,
    SuccessResponse,
)
from .processors import DataProcessor, TransformationProcessor, ValidationProcessor
from .monitoring import ProcessingMonitor
from .config import get_processing_config
from shared.utils import logger, generate_id, get_timestamp, measure_time

# Create routers
processing_router = APIRouter()
transformation_router = APIRouter()
validation_router = APIRouter()
enrichment_router = APIRouter()
aggregation_router = APIRouter()
ml_router = APIRouter()
health_router = APIRouter()
metrics_router = APIRouter()
admin_router = APIRouter()

# Initialize components
monitor = ProcessingMonitor()
config = get_processing_config()

# In-memory storage (in production, use a real database)
processing_jobs: Dict[str, ProcessingJob] = {}


# Health check endpoints
@health_router.get("/")
async def health_check():
    """Basic health check."""
    return {
        "status": "healthy",
        "timestamp": get_timestamp(),
        "service": "data-processing-engine",
    }


@health_router.get("/detailed")
async def detailed_health_check():
    """Detailed health check with system information."""
    from shared.utils import get_system_info, get_process_info
    
    return {
        "status": "healthy",
        "timestamp": get_timestamp(),
        "service": "data-processing-engine",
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


@metrics_router.get("/processing")
async def get_processing_metrics():
    """Get processing-specific metrics."""
    return await monitor.get_processing_metrics()


# Processing job endpoints
@processing_router.post("/jobs", response_model=ProcessingJobResponse, status_code=status.HTTP_201_CREATED)
async def create_processing_job(request: CreateProcessingJobRequest) -> ProcessingJobResponse:
    """Create a new processing job."""
    try:
        # Create processing job
        job_id = generate_id(prefix="proc")
        job = ProcessingJob(
            id=job_id,
            name=request.name,
            description=request.description,
            config=request.config or ProcessingConfig(),
            input_data=request.input_data,
            input_source=request.input_source,
            input_format=request.input_format,
            output_destination=request.output_destination,
            output_format=request.output_format,
            pipeline=request.pipeline,
            transformations=request.transformations or [],
            validations=request.validations or [],
            enrichments=request.enrichments or [],
            aggregations=request.aggregations or [],
            tags=request.tags,
            created_by=request.created_by,
            assigned_to=request.assigned_to,
        )
        
        # Store job
        processing_jobs[job_id] = job
        
        logger(
            level="INFO",
            message=f"Created processing job: {job_id}",
            extra={"job_id": job_id, "name": request.name}
        )
        
        return ProcessingJobResponse(
            success=True,
            job=job,
            message="Processing job created successfully",
            can_start=True,
            can_stop=False,
            can_pause=False,
            can_resume=False,
            can_retry=False,
            can_cancel=True,
        )
    
    except Exception as e:
        logger(level="ERROR", message=f"Error creating processing job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create processing job: {str(e)}"
        )


@processing_router.get("/jobs", response_model=JobListResponse)
async def list_processing_jobs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[ProcessingStatus] = None,
    search: Optional[str] = None,
) -> JobListResponse:
    """List all processing jobs with pagination and filtering."""
    try:
        # Filter jobs
        filtered_jobs = list(processing_jobs.values())
        
        if status:
            filtered_jobs = [j for j in filtered_jobs if j.status == status]
        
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
        logger(level="ERROR", message=f"Error listing processing jobs: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list processing jobs: {str(e)}"
        )


@processing_router.get("/jobs/{job_id}", response_model=ProcessingJobResponse)
async def get_processing_job(job_id: str = Path(..., description="Processing job ID")) -> ProcessingJobResponse:
    """Get a specific processing job by ID."""
    try:
        if job_id not in processing_jobs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Processing job not found: {job_id}"
            )
        
        job = processing_jobs[job_id]
        
        return ProcessingJobResponse(
            success=True,
            job=job,
            message="Processing job retrieved successfully",
            can_start=job.status in [ProcessingStatus.PENDING, ProcessingStatus.FAILED, ProcessingStatus.CANCELLED],
            can_stop=job.status == ProcessingStatus.RUNNING,
            can_pause=job.status == ProcessingStatus.RUNNING,
            can_resume=job.status == ProcessingStatus.PAUSED,
            can_retry=job.status == ProcessingStatus.FAILED,
            can_cancel=job.status in [ProcessingStatus.PENDING, ProcessingStatus.RUNNING, ProcessingStatus.RETRYING],
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error getting processing job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get processing job: {str(e)}"
        )


@processing_router.post("/jobs/{job_id}/start", response_model=ProcessingJobResponse)
async def start_processing_job(job_id: str = Path(..., description="Processing job ID")) -> ProcessingJobResponse:
    """Start a processing job."""
    try:
        if job_id not in processing_jobs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Processing job not found: {job_id}"
            )
        
        job = processing_jobs[job_id]
        
        # Check if job can be started
        if job.status not in [ProcessingStatus.PENDING, ProcessingStatus.FAILED, ProcessingStatus.CANCELLED]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot start job with status: {job.status}"
            )
        
        # Update job status
        job.status = ProcessingStatus.RUNNING
        job.started_at = datetime.utcnow()
        job.updated_at = datetime.utcnow()
        
        # Start job processing in background
        asyncio.create_task(process_processing_job(job_id))
        
        logger(
            level="INFO",
            message=f"Started processing job: {job_id}",
            extra={"job_id": job_id}
        )
        
        return ProcessingJobResponse(
            success=True,
            job=job,
            message="Processing job started successfully",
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
        logger(level="ERROR", message=f"Error starting processing job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start processing job: {str(e)}"
        )


@processing_router.post("/jobs/{job_id}/stop", response_model=ProcessingJobResponse)
async def stop_processing_job(job_id: str = Path(..., description="Processing job ID")) -> ProcessingJobResponse:
    """Stop a running processing job."""
    try:
        if job_id not in processing_jobs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Processing job not found: {job_id}"
            )
        
        job = processing_jobs[job_id]
        
        # Check if job can be stopped
        if job.status != ProcessingStatus.RUNNING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot stop job with status: {job.status}"
            )
        
        # Update job status
        job.status = ProcessingStatus.CANCELLED
        job.updated_at = datetime.utcnow()
        
        logger(
            level="INFO",
            message=f"Stopped processing job: {job_id}",
            extra={"job_id": job_id}
        )
        
        return ProcessingJobResponse(
            success=True,
            job=job,
            message="Processing job stopped successfully",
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
        logger(level="ERROR", message=f"Error stopping processing job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to stop processing job: {str(e)}"
        )


# Direct data processing endpoints
@processing_router.post("/process", response_model=ProcessingResult)
async def process_data(request: ProcessDataRequest) -> ProcessingResult:
    """Process data directly without creating a job."""
    try:
        # Create a temporary job for tracking
        job_id = generate_id(prefix="temp")
        job = ProcessingJob(
            id=job_id,
            name=f"Direct processing",
            config=request.config or ProcessingConfig(),
            input_data=request.data,
            status=ProcessingStatus.RUNNING,
            started_at=datetime.utcnow(),
        )
        processing_jobs[job_id] = job
        
        start_time = datetime.utcnow()
        
        try:
            # Convert data to DataFrame if possible
            if isinstance(request.data, list):
                df = pd.DataFrame(request.data)
            elif isinstance(request.data, dict):
                df = pd.DataFrame([request.data])
            else:
                df = pd.DataFrame()
            
            input_records = len(df)
            
            # Apply transformations
            if request.transformations:
                processor = TransformationProcessor()
                for transform in request.transformations:
                    df = await processor.apply_transformation(df, transform)
            
            # Apply validations
            if request.validations:
                validator = ValidationProcessor()
                validation_result = await validator.validate_data(df, request.validations)
            else:
                validation_result = None
            
            # Apply enrichments
            if request.enrichments:
                from .enrichers import DataEnricher
                enricher = DataEnricher()
                for enrichment in request.enrichments:
                    df = await enricher.enrich_data(df, enrichment)
            
            # Apply aggregations
            if request.aggregations:
                from .aggregators import DataAggregator
                aggregator = DataAggregator()
                df = await aggregator.aggregate_data(df, request.aggregations)
            
            # Convert back to list
            output_data = df.to_dict(orient="records")
            output_records = len(output_data)
            
            # Update job
            job.status = ProcessingStatus.COMPLETED
            job.output_data = output_data
            job.records_processed = input_records
            job.completed_at = datetime.utcnow()
            job.updated_at = datetime.utcnow()
            
            processing_time = (datetime.utcnow() - start_time).total_seconds()
            
            logger(
                level="INFO",
                message=f"Direct processing completed: {input_records} -> {output_records} records",
                extra={"job_id": job_id, "input_records": input_records, "output_records": output_records}
            )
            
            return ProcessingResult(
                success=True,
                job_id=job_id,
                status=ProcessingStatus.COMPLETED,
                data=output_data,
                records_processed=input_records,
                records_output=output_records,
                processing_time=processing_time,
            )
        
        except Exception as e:
            # Update job with error
            job.status = ProcessingStatus.FAILED
            job.error_message = str(e)
            job.completed_at = datetime.utcnow()
            job.updated_at = datetime.utcnow()
            
            logger(level="ERROR", message=f"Direct processing failed: {str(e)}", extra={"job_id": job_id})
            
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to process data: {str(e)}"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger(level="ERROR", message=f"Error in direct processing: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process data: {str(e)}"
        )


# Transformation endpoints
@transformation_router.post("/apply", response_model=Dict[str, Any])
async def apply_transformation(request: TransformDataRequest) -> Dict[str, Any]:
    """Apply transformations to data."""
    try:
        # Convert data to DataFrame
        if isinstance(request.data, list):
            df = pd.DataFrame(request.data)
        elif isinstance(request.data, dict):
            df = pd.DataFrame([request.data])
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid data format"
            )
        
        processor = TransformationProcessor()
        
        # Apply transformations
        for transform in request.transformations:
            df = await processor.apply_transformation(df, transform)
        
        # Convert back to list
        result = df.to_dict(orient="records")
        
        return {
            "success": True,
            "data": result,
            "records": len(result),
        }
    
    except Exception as e:
        logger(level="ERROR", message=f"Error applying transformation: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to apply transformation: {str(e)}"
        )


# Validation endpoints
@validation_router.post("/validate", response_model=Dict[str, Any])
async def validate_data(request: ValidateDataRequest) -> Dict[str, Any]:
    """Validate data against rules."""
    try:
        # Convert data to DataFrame
        if isinstance(request.data, list):
            df = pd.DataFrame(request.data)
        elif isinstance(request.data, dict):
            df = pd.DataFrame([request.data])
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid data format"
            )
        
        validator = ValidationProcessor()
        result = await validator.validate_data(df, request.validations, request.schema)
        
        return {
            "success": True,
            "is_valid": result.is_valid,
            "total_records": result.total_records,
            "valid_records": result.valid_records,
            "invalid_records": result.invalid_records,
            "errors": result.errors,
            "warnings": result.warnings,
            "score": result.score,
        }
    
    except Exception as e:
        logger(level="ERROR", message=f"Error validating data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to validate data: {str(e)}"
        )


# Enrichment endpoints
@enrichment_router.post("/enrich", response_model=Dict[str, Any])
async def enrich_data(request: EnrichDataRequest) -> Dict[str, Any]:
    """Enrich data with additional information."""
    try:
        # Convert data to DataFrame
        if isinstance(request.data, list):
            df = pd.DataFrame(request.data)
        elif isinstance(request.data, dict):
            df = pd.DataFrame([request.data])
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid data format"
            )
        
        from .enrichers import DataEnricher
        enricher = DataEnricher()
        
        # Apply enrichments
        for enrichment in request.enrichments:
            df = await enricher.enrich_data(df, enrichment)
        
        # Convert back to list
        result = df.to_dict(orient="records")
        
        return {
            "success": True,
            "data": result,
            "records": len(result),
        }
    
    except Exception as e:
        logger(level="ERROR", message=f"Error enriching data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to enrich data: {str(e)}"
        )


# Aggregation endpoints
@aggregation_router.post("/aggregate", response_model=Dict[str, Any])
async def aggregate_data(request: AggregateDataRequest) -> Dict[str, Any]:
    """Aggregate data."""
    try:
        # Convert data to DataFrame
        if isinstance(request.data, list):
            df = pd.DataFrame(request.data)
        elif isinstance(request.data, dict):
            df = pd.DataFrame([request.data])
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid data format"
            )
        
        from .aggregators import DataAggregator
        aggregator = DataAggregator()
        
        # Apply aggregations
        result_df = await aggregator.aggregate_data(df, request.aggregations, request.group_by)
        
        # Convert back to list
        result = result_df.to_dict(orient="records")
        
        return {
            "success": True,
            "data": result,
            "records": len(result),
        }
    
    except Exception as e:
        logger(level="ERROR", message=f"Error aggregating data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to aggregate data: {str(e)}"
        )


# ML endpoints
@ml_router.post("/predict", response_model=MLModelResult)
async def ml_predict(request: MLModelRequest) -> MLModelResult:
    """Make predictions using ML model."""
    try:
        from .ml_processors import MLProcessor
        processor = MLProcessor()
        
        result = await processor.predict(
            model_id=request.model_id,
            data=request.data,
            parameters=request.parameters,
        )
        
        return result
    
    except Exception as e:
        logger(level="ERROR", message=f"Error in ML prediction: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to make prediction: {str(e)}"
        )


@ml_router.post("/train", response_model=MLModelResult)
async def ml_train(request: MLModelRequest) -> MLModelResult:
    """Train an ML model."""
    try:
        from .ml_processors import MLProcessor
        processor = MLProcessor()
        
        result = await processor.train(
            model_config=request.model_config,
            data=request.data,
            parameters=request.parameters,
        )
        
        return result
    
    except Exception as e:
        logger(level="ERROR", message=f"Error in ML training: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to train model: {str(e)}"
        )


@ml_router.post("/anomaly-detect", response_model=AnomalyDetectionResult)
async def detect_anomalies(request: MLModelRequest) -> AnomalyDetectionResult:
    """Detect anomalies in data."""
    try:
        from .ml_processors import AnomalyDetectionProcessor
        processor = AnomalyDetectionProcessor()
        
        result = await processor.detect(
            data=request.data,
            parameters=request.parameters,
        )
        
        return result
    
    except Exception as e:
        logger(level="ERROR", message=f"Error in anomaly detection: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to detect anomalies: {str(e)}"
        )


@ml_router.post("/time-series-forecast", response_model=TimeSeriesResult)
async def forecast_time_series(request: MLModelRequest) -> TimeSeriesResult:
    """Forecast time series data."""
    try:
        from .ml_processors import TimeSeriesProcessor
        processor = TimeSeriesProcessor()
        
        result = await processor.forecast(
            data=request.data,
            parameters=request.parameters,
        )
        
        return result
    
    except Exception as e:
        logger(level="ERROR", message=f"Error in time series forecasting: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to forecast time series: {str(e)}"
        )


# Helper functions
async def process_processing_job(job_id: str) -> None:
    """Process a processing job in the background."""
    try:
        if job_id not in processing_jobs:
            logger(level="ERROR", message=f"Job not found: {job_id}")
            return
        
        job = processing_jobs[job_id]
        
        # Update job status
        job.status = ProcessingStatus.TRANSFORMING
        job.updated_at = datetime.utcnow()
        
        # Simulate processing (in production, this would execute actual transformations)
        await asyncio.sleep(2)
        
        job.status = ProcessingStatus.VALIDATING
        job.progress = 25.0
        job.updated_at = datetime.utcnow()
        
        await asyncio.sleep(2)
        
        job.status = ProcessingStatus.ENRICHING
        job.progress = 50.0
        job.updated_at = datetime.utcnow()
        
        await asyncio.sleep(2)
        
        job.status = ProcessingStatus.AGGREGATING
        job.progress = 75.0
        job.updated_at = datetime.utcnow()
        
        await asyncio.sleep(2)
        
        # Complete job
        job.status = ProcessingStatus.COMPLETED
        job.progress = 100.0
        job.records_processed = 500
        job.bytes_processed = 204800
        job.completed_at = datetime.utcnow()
        job.updated_at = datetime.utcnow()
        
        logger(
            level="INFO",
            message=f"Completed processing job: {job_id}",
            extra={"job_id": job_id, "records_processed": job.records_processed}
        )
    
    except Exception as e:
        if job_id in processing_jobs:
            job = processing_jobs[job_id]
            job.status = ProcessingStatus.FAILED
            job.error_message = str(e)
            job.completed_at = datetime.utcnow()
            job.updated_at = datetime.utcnow()
        
        logger(level="ERROR", message=f"Error processing job {job_id}: {str(e)}")


# Export all routers
__all__ = [
    "processing_router",
    "transformation_router",
    "validation_router",
    "enrichment_router",
    "aggregation_router",
    "ml_router",
    "health_router",
    "metrics_router",
    "admin_router",
]
