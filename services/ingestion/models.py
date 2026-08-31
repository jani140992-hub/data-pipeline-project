"""
Data models for the Data Ingestion Service.
This module defines all the data models used throughout the ingestion service.
"""

from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Union, Literal
from enum import Enum
from pydantic import BaseModel, Field, validator, constr, EmailStr, HttpUrl
from decimal import Decimal
import uuid
import json

# Enums for various data types and statuses


class DataSourceType(str, Enum):
    """Types of data sources."""
    API = "api"
    DATABASE = "database"
    FILE = "file"
    STREAM = "stream"
    KAFKA = "kafka"
    RABBITMQ = "rabbitmq"
    S3 = "s3"
    GCS = "gcs"
    AZURE = "azure"
    WEBHOOK = "webhook"
    FTP = "ftp"
    SFTP = "sftp"
    MONGODB = "mongodb"
    REDIS = "redis"
    ELASTICSEARCH = "elasticsearch"
    SNOWFLAKE = "snowflake"
    BIGQUERY = "bigquery"
    DATABRICKS = "databricks"


class DataFormat(str, Enum):
    """Supported data formats."""
    JSON = "json"
    CSV = "csv"
    XML = "xml"
    PARQUET = "parquet"
    AVRO = "avro"
    ORC = "orc"
    EXCEL = "excel"
    YAML = "yaml"
    PROTOBUF = "protobuf"
    MSGPACK = "msgpack"
    PICKLE = "pickle"
    HDF5 = "hdf5"
    FEATHER = "feather"
    TEXT = "text"
    BINARY = "binary"


class IngestionStatus(str, Enum):
    """Status of ingestion jobs."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"
    RETRYING = "retrying"
    VALIDATING = "validating"
    PROCESSING = "processing"
    STORING = "storing"


class ValidationStatus(str, Enum):
    """Status of data validation."""
    VALID = "valid"
    INVALID = "invalid"
    PARTIAL = "partial"
    PENDING = "pending"
    SKIPPED = "skipped"


class ProcessingStatus(str, Enum):
    """Status of data processing."""
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class QualityLevel(str, Enum):
    """Data quality levels."""
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"
    CRITICAL = "critical"


class Priority(str, Enum):
    """Job priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Frequency(str, Enum):
    """Scheduling frequency."""
    ONCE = "once"
    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"
    CUSTOM = "custom"
    REALTIME = "realtime"


# Base models


class BaseModelWithTimestamp(BaseModel):
    """Base model with timestamp fields."""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
        }


class BaseModelWithID(BaseModelWithTimestamp):
    """Base model with ID field."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))


# Data source models


class DataSourceConfig(BaseModel):
    """Configuration for a data source."""
    type: DataSourceType
    connection_params: Dict[str, Any] = Field(default_factory=dict)
    auth_params: Optional[Dict[str, Any]] = None
    timeout: int = Field(default=30, ge=1, le=300)
    retry_attempts: int = Field(default=3, ge=0, le=10)
    retry_delay: int = Field(default=5, ge=0, le=60)
    batch_size: Optional[int] = Field(default=None, ge=1, le=10000)
    max_records: Optional[int] = Field(default=None, ge=1)
    compression: Optional[str] = None
    encryption: Optional[Dict[str, Any]] = None
    
    @validator("connection_params")
    def validate_connection_params(cls, v):
        if not isinstance(v, dict):
            raise ValueError("connection_params must be a dictionary")
        return v


class DataSource(BaseModelWithID):
    """Data source configuration."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    source_type: DataSourceType
    config: DataSourceConfig
    format: DataFormat = DataFormat.JSON
    schema: Optional[Dict[str, Any]] = None
    is_active: bool = True
    is_validated: bool = False
    last_validated: Optional[datetime] = None
    last_ingested: Optional[datetime] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    tags: List[str] = Field(default_factory=list)
    owner: Optional[str] = None
    department: Optional[str] = None
    
    @validator("name")
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError("name cannot be empty")
        return v.strip()


# Ingestion job models


class IngestionSchedule(BaseModel):
    """Scheduling configuration for ingestion jobs."""
    frequency: Frequency = Frequency.ONCE
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    cron_expression: Optional[str] = None
    timezone: str = "UTC"
    run_immediately: bool = False
    
    @validator("cron_expression")
    def validate_cron(cls, v, values):
        if values.get("frequency") == Frequency.CUSTOM and not v:
            raise ValueError("cron_expression is required for custom frequency")
        return v


class IngestionConfig(BaseModel):
    """Configuration for an ingestion job."""
    source_id: str
    destination_config: Dict[str, Any] = Field(default_factory=dict)
    transformation_rules: Optional[List[Dict[str, Any]]] = None
    validation_rules: Optional[List[Dict[str, Any]]] = None
    enrichment_config: Optional[Dict[str, Any]] = None
    quality_checks: Optional[List[Dict[str, Any]]] = None
    notification_config: Optional[Dict[str, Any]] = None
    schedule: IngestionSchedule = Field(default_factory=IngestionSchedule)
    priority: Priority = Priority.MEDIUM
    max_retries: int = Field(default=3, ge=0, le=10)
    retry_delay: int = Field(default=5, ge=0, le=60)
    timeout: int = Field(default=300, ge=1, le=3600)
    parallel_processing: bool = False
    batch_size: int = Field(default=1000, ge=1, le=10000)
    chunk_size: int = Field(default=100, ge=1, le=1000)
    enable_validation: bool = True
    enable_transformation: bool = True
    enable_enrichment: bool = True
    enable_quality_check: bool = True
    enable_monitoring: bool = True
    enable_caching: bool = False
    cache_ttl: int = Field(default=300, ge=0, le=86400)
    enable_compression: bool = False
    enable_encryption: bool = False
    
    @validator("source_id")
    def validate_source_id(cls, v):
        if not v or not v.strip():
            raise ValueError("source_id cannot be empty")
        return v.strip()


class IngestionJob(BaseModelWithID):
    """Ingestion job model."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    config: IngestionConfig
    status: IngestionStatus = IngestionStatus.PENDING
    progress: float = Field(default=0.0, ge=0.0, le=100.0)
    records_processed: int = Field(default=0, ge=0)
    records_failed: int = Field(default=0, ge=0)
    records_total: Optional[int] = Field(default=None, ge=0)
    bytes_processed: int = Field(default=0, ge=0)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    error_details: Optional[Dict[str, Any]] = None
    warnings: List[str] = Field(default_factory=list)
    metrics: Dict[str, Any] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    tags: List[str] = Field(default_factory=list)
    created_by: Optional[str] = None
    assigned_to: Optional[str] = None
    parent_job_id: Optional[str] = None
    child_job_ids: List[str] = Field(default_factory=list)
    retry_count: int = Field(default=0, ge=0)
    last_retry_at: Optional[datetime] = None
    
    @validator("progress")
    def validate_progress(cls, v):
        return round(v, 2)
    
    @property
    def duration(self) -> Optional[float]:
        """Calculate job duration in seconds."""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        elif self.started_at:
            return (datetime.utcnow() - self.started_at).total_seconds()
        return None
    
    @property
    def success_rate(self) -> Optional[float]:
        """Calculate success rate percentage."""
        if self.records_processed > 0:
            return round((self.records_processed - self.records_failed) / self.records_processed * 100, 2)
        return None
    
    @property
    def is_running(self) -> bool:
        """Check if job is currently running."""
        return self.status == IngestionStatus.RUNNING
    
    @property
    def is_completed(self) -> bool:
        """Check if job is completed."""
        return self.status == IngestionStatus.COMPLETED
    
    @property
    def is_failed(self) -> bool:
        """Check if job has failed."""
        return self.status == IngestionStatus.FAILED


# Data record models


class DataRecord(BaseModelWithID):
    """Individual data record."""
    job_id: str
    source_id: str
    data: Dict[str, Any]
    raw_data: Optional[Union[str, bytes]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    validation_status: ValidationStatus = ValidationStatus.PENDING
    validation_errors: List[str] = Field(default_factory=list)
    quality_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    quality_level: Optional[QualityLevel] = None
    processing_status: ProcessingStatus = ProcessingStatus.QUEUED
    processing_errors: List[str] = Field(default_factory=list)
    transformed_data: Optional[Dict[str, Any]] = None
    enriched_data: Optional[Dict[str, Any]] = None
    indexed: bool = False
    archived: bool = False
    received_at: datetime = Field(default_factory=datetime.utcnow)
    processed_at: Optional[datetime] = None
    
    @validator("quality_score")
    def validate_quality_score(cls, v):
        if v is not None:
            return round(v, 4)
        return v
    
    @property
    def age(self) -> float:
        """Calculate record age in seconds."""
        return (datetime.utcnow() - self.received_at).total_seconds()
    
    @property
    def is_valid(self) -> bool:
        """Check if record is valid."""
        return self.validation_status == ValidationStatus.VALID
    
    @property
    def is_processed(self) -> bool:
        """Check if record has been processed."""
        return self.processing_status == ProcessingStatus.COMPLETED


# Validation models


class ValidationResult(BaseModel):
    """Result of data validation."""
    is_valid: bool
    status: ValidationStatus
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    score: float = Field(default=0.0, ge=0.0, le=1.0)
    details: Dict[str, Any] = Field(default_factory=dict)
    validated_at: datetime = Field(default_factory=datetime.utcnow)
    validator_version: str = "1.0.0"
    
    @property
    def error_count(self) -> int:
        """Get number of errors."""
        return len(self.errors)
    
    @property
    def warning_count(self) -> int:
        """Get number of warnings."""
        return len(self.warnings)
    
    @property
    def has_errors(self) -> bool:
        """Check if validation has errors."""
        return len(self.errors) > 0
    
    @property
    def has_warnings(self) -> bool:
        """Check if validation has warnings."""
        return len(self.warnings) > 0


class ValidationRule(BaseModel):
    """Validation rule definition."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    field: Optional[str] = None
    rule_type: str  # required, pattern, range, length, custom, etc.
    parameters: Dict[str, Any] = Field(default_factory=dict)
    severity: str = "error"  # error, warning, info
    enabled: bool = True
    category: Optional[str] = None
    
    @validator("rule_type")
    def validate_rule_type(cls, v):
        valid_types = ["required", "pattern", "range", "length", "type", "custom", "reference", "uniqueness"]
        if v not in valid_types:
            raise ValueError(f"rule_type must be one of {valid_types}")
        return v


class SchemaDefinition(BaseModel):
    """Data schema definition."""
    name: constr(min_length=1, max_length=255)
    version: str = "1.0.0"
    fields: List[Dict[str, Any]]
    metadata: Dict[str, Any] = Field(default_factory=dict)
    strict: bool = False
    allow_additional_fields: bool = True
    
    @validator("fields")
    def validate_fields(cls, v):
        if not v:
            raise ValueError("fields cannot be empty")
        for field in v:
            if "name" not in field or "type" not in field:
                raise ValueError("each field must have 'name' and 'type'")
        return v


# Transformation models


class TransformationRule(BaseModel):
    """Data transformation rule."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    transformation_type: str  # map, filter, aggregate, join, split, format, calculate, etc.
    source_field: Optional[str] = None
    target_field: Optional[str] = None
    parameters: Dict[str, Any] = Field(default_factory=dict)
    condition: Optional[str] = None
    order: int = Field(default=0, ge=0)
    enabled: bool = True
    
    @validator("transformation_type")
    def validate_transformation_type(cls, v):
        valid_types = ["map", "filter", "aggregate", "join", "split", "format", "calculate", "normalize", "enrich", "deduplicate"]
        if v not in valid_types:
            raise ValueError(f"transformation_type must be one of {valid_types}")
        return v


class TransformationPipeline(BaseModel):
    """Pipeline of transformation rules."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    rules: List[TransformationRule]
    parallel: bool = False
    stop_on_error: bool = False
    
    @validator("rules")
    def validate_rules(cls, v):
        if not v:
            raise ValueError("rules cannot be empty")
        return sorted(v, key=lambda x: x.order)


# Enrichment models


class EnrichmentConfig(BaseModel):
    """Data enrichment configuration."""
    source: str  # api, database, file, etc.
    type: str  # lookup, calculation, geocoding, nlp, etc.
    parameters: Dict[str, Any] = Field(default_factory=dict)
    field_mappings: Dict[str, str] = Field(default_factory=dict)
    cache_enabled: bool = True
    cache_ttl: int = Field(default=3600, ge=0)
    fallback_enabled: bool = False
    fallback_value: Optional[Any] = None


class EnrichmentResult(BaseModel):
    """Result of data enrichment."""
    success: bool
    enriched_data: Dict[str, Any] = Field(default_factory=dict)
    source: Optional[str] = None
    cache_hit: bool = False
    processing_time: float = Field(default=0.0, ge=0.0)
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)


# Quality check models


class QualityCheck(BaseModel):
    """Data quality check definition."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    check_type: str  # completeness, accuracy, consistency, validity, uniqueness, timeliness
    parameters: Dict[str, Any] = Field(default_factory=dict)
    threshold: float = Field(default=0.95, ge=0.0, le=1.0)
    severity: str = "error"
    enabled: bool = True
    
    @validator("check_type")
    def validate_check_type(cls, v):
        valid_types = ["completeness", "accuracy", "consistency", "validity", "uniqueness", "timeliness", "integrity"]
        if v not in valid_types:
            raise ValueError(f"check_type must be one of {valid_types}")
        return v


class QualityReport(BaseModel):
    """Data quality report."""
    overall_score: float = Field(default=0.0, ge=0.0, le=1.0)
    overall_level: QualityLevel = QualityLevel.FAIR
    checks: List[Dict[str, Any]] = Field(default_factory=list)
    passed_checks: int = Field(default=0, ge=0)
    failed_checks: int = Field(default=0, ge=0)
    warning_checks: int = Field(default=0, ge=0)
    total_records: int = Field(default=0, ge=0)
    valid_records: int = Field(default=0, ge=0)
    invalid_records: int = Field(default=0, ge=0)
    issues: List[Dict[str, Any]] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    
    @property
    def pass_rate(self) -> float:
        """Calculate pass rate percentage."""
        if self.total_records > 0:
            return round(self.valid_records / self.total_records * 100, 2)
        return 0.0
    
    @property
    def fail_rate(self) -> float:
        """Calculate fail rate percentage."""
        if self.total_records > 0:
            return round(self.invalid_records / self.total_records * 100, 2)
        return 0.0


# Storage models


class StorageConfig(BaseModel):
    """Storage configuration."""
    type: str  # local, s3, gcs, azure, database
    path: Optional[str] = None
    bucket: Optional[str] = None
    connection_params: Dict[str, Any] = Field(default_factory=dict)
    compression: Optional[str] = None
    encryption: Optional[Dict[str, Any]] = None
    partitioning: Optional[Dict[str, Any]] = None
    format: DataFormat = DataFormat.PARQUET
    overwrite: bool = False
    append: bool = False


class StorageResult(BaseModel):
    """Result of storage operation."""
    success: bool
    path: Optional[str] = None
    bytes_written: int = Field(default=0, ge=0)
    records_written: int = Field(default=0, ge=0)
    processing_time: float = Field(default=0.0, ge=0.0)
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


# Notification models


class NotificationConfig(BaseModel):
    """Notification configuration."""
    channels: List[str] = Field(default_factory=list)  # email, slack, pagerduty, webhook
    recipients: List[str] = Field(default_factory=list)
    template: Optional[str] = None
    on_success: bool = True
    on_failure: bool = True
    on_warning: bool = False
    on_completion: bool = False
    rate_limit: int = Field(default=10, ge=1)
    cooldown_period: int = Field(default=300, ge=0)


class NotificationMessage(BaseModel):
    """Notification message."""
    subject: str
    body: str
    priority: str = "normal"
    channels: List[str] = Field(default_factory=list)
    recipients: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    sent_at: Optional[datetime] = None


# API request/response models


class CreateDataSourceRequest(BaseModel):
    """Request to create a data source."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    source_type: DataSourceType
    config: DataSourceConfig
    format: DataFormat = DataFormat.JSON
    schema: Optional[Dict[str, Any]] = None
    tags: List[str] = Field(default_factory=list)
    owner: Optional[str] = None
    department: Optional[str] = None


class UpdateDataSourceRequest(BaseModel):
    """Request to update a data source."""
    name: Optional[constr(min_length=1, max_length=255)] = None
    description: Optional[str] = None
    config: Optional[DataSourceConfig] = None
    format: Optional[DataFormat] = None
    schema: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None
    tags: Optional[List[str]] = None
    owner: Optional[str] = None
    department: Optional[str] = None


class CreateIngestionJobRequest(BaseModel):
    """Request to create an ingestion job."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    config: IngestionConfig
    tags: List[str] = Field(default_factory=list)
    created_by: Optional[str] = None
    assigned_to: Optional[str] = None


class UpdateIngestionJobRequest(BaseModel):
    """Request to update an ingestion job."""
    name: Optional[constr(min_length=1, max_length=255)] = None
    description: Optional[str] = None
    config: Optional[IngestionConfig] = None
    tags: Optional[List[str]] = None
    assigned_to: Optional[str] = None


class IngestDataRequest(BaseModel):
    """Request to ingest data directly."""
    source_id: str
    data: Union[Dict[str, Any], List[Dict[str, Any]], str, bytes]
    format: DataFormat = DataFormat.JSON
    metadata: Dict[str, Any] = Field(default_factory=dict)
    validation_enabled: bool = True
    transformation_enabled: bool = True
    enrichment_enabled: bool = True
    async_processing: bool = False


class IngestDataResponse(BaseModel):
    """Response for data ingestion."""
    job_id: str
    status: IngestionStatus
    records_received: int = Field(default=0, ge=0)
    records_accepted: int = Field(default=0, ge=0)
    records_rejected: int = Field(default=0, ge=0)
    validation_result: Optional[ValidationResult] = None
    processing_time: float = Field(default=0.0, ge=0.0)
    message: str
    warnings: List[str] = Field(default_factory=list)


class DataSourceResponse(BaseModel):
    """Response for data source operations."""
    success: bool
    data_source: Optional[DataSource] = None
    message: str
    validation_result: Optional[ValidationResult] = None


class IngestionJobResponse(BaseModel):
    """Response for ingestion job operations."""
    success: bool
    job: Optional[IngestionJob] = None
    message: str
    can_start: bool = False
    can_stop: bool = False
    can_pause: bool = False
    can_resume: bool = False
    can_retry: bool = False
    can_cancel: bool = False


class JobListResponse(BaseModel):
    """Response for job list operations."""
    success: bool
    jobs: List[IngestionJob] = Field(default_factory=list)
    total: int = Field(default=0, ge=0)
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    has_more: bool = False


class DataSourceListResponse(BaseModel):
    """Response for data source list operations."""
    success: bool
    data_sources: List[DataSource] = Field(default_factory=list)
    total: int = Field(default=0, ge=0)
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    has_more: bool = False


class MetricsResponse(BaseModel):
    """Response for metrics operations."""
    success: bool
    metrics: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class HealthResponse(BaseModel):
    """Response for health check operations."""
    status: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    service: str
    version: str
    dependencies: Dict[str, Any] = Field(default_factory=dict)
    system: Optional[Dict[str, Any]] = None


class ErrorResponse(BaseModel):
    """Standard error response."""
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    request_id: Optional[str] = None


class SuccessResponse(BaseModel):
    """Standard success response."""
    success: bool = True
    message: str
    data: Optional[Any] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    request_id: Optional[str] = None


# Pagination models


class PaginationParams(BaseModel):
    """Pagination parameters."""
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    sort_by: Optional[str] = None
    sort_order: Optional[str] = Field(default="asc")
    filter_by: Optional[Dict[str, Any]] = None
    
    @validator("sort_order")
    def validate_sort_order(cls, v):
        if v and v.lower() not in ["asc", "desc"]:
            raise ValueError("sort_order must be 'asc' or 'desc'")
        return v.lower() if v else v


class PaginatedResponse(BaseModel):
    """Generic paginated response."""
    items: List[Any] = Field(default_factory=list)
    total: int = Field(default=0, ge=0)
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    total_pages: int = Field(default=0, ge=0)
    has_next: bool = False
    has_previous: bool = False
    
    @classmethod
    def create(cls, items: List[Any], total: int, page: int, page_size: int) -> "PaginatedResponse":
        """Create a paginated response."""
        total_pages = (total + page_size - 1) // page_size
        return cls(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_previous=page > 1,
        )


# Search and filter models


class SearchParams(BaseModel):
    """Search parameters."""
    query: Optional[str] = None
    fields: Optional[List[str]] = None
    filters: Dict[str, Any] = Field(default_factory=dict)
    date_range: Optional[Dict[str, datetime]] = None
    numeric_range: Optional[Dict[str, Dict[str, float]]] = None
    exact_match: bool = False
    case_sensitive: bool = False


class SearchResult(BaseModel):
    """Search result."""
    items: List[Any] = Field(default_factory=list)
    total: int = Field(default=0, ge=0)
    query: Optional[str] = None
    search_time: float = Field(default=0.0, ge=0.0)
    facets: Dict[str, Any] = Field(default_factory=dict)


# Export models


class ExportRequest(BaseModel):
    """Request to export data."""
    job_id: str
    format: DataFormat = DataFormat.CSV
    filters: Optional[Dict[str, Any]] = None
    fields: Optional[List[str]] = None
    compression: Optional[str] = None
    include_metadata: bool = False
    chunk_size: int = Field(default=1000, ge=1, le=10000)


class ExportResponse(BaseModel):
    """Response for export operations."""
    success: bool
    export_id: str
    status: str
    file_path: Optional[str] = None
    download_url: Optional[str] = None
    records_exported: int = Field(default=0, ge=0)
    file_size: int = Field(default=0, ge=0)
    expires_at: Optional[datetime] = None
    message: str


# Statistics models


class IngestionStatistics(BaseModel):
    """Ingestion statistics."""
    total_jobs: int = Field(default=0, ge=0)
    active_jobs: int = Field(default=0, ge=0)
    completed_jobs: int = Field(default=0, ge=0)
    failed_jobs: int = Field(default=0, ge=0)
    total_records_processed: int = Field(default=0, ge=0)
    total_bytes_processed: int = Field(default=0, ge=0)
    average_processing_time: float = Field(default=0.0, ge=0.0)
    success_rate: float = Field(default=0.0, ge=0.0, le=100.0)
    peak_concurrent_jobs: int = Field(default=0, ge=0)
    total_data_sources: int = Field(default=0, ge=0)
    active_data_sources: int = Field(default=0, ge=0)
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None


class DataSourceStatistics(BaseModel):
    """Data source statistics."""
    source_id: str
    source_name: str
    total_ingestions: int = Field(default=0, ge=0)
    successful_ingestions: int = Field(default=0, ge=0)
    failed_ingestions: int = Field(default=0, ge=0)
    total_records: int = Field(default=0, ge=0)
    total_bytes: int = Field(default=0, ge=0)
    average_record_size: float = Field(default=0.0, ge=0.0)
    last_ingestion: Optional[datetime] = None
    average_latency: float = Field(default=0.0, ge=0.0)
    uptime_percentage: float = Field(default=100.0, ge=0.0, le=100.0)


# Audit models


class AuditLog(BaseModelWithID):
    """Audit log entry."""
    action: str
    entity_type: str
    entity_id: str
    user_id: Optional[str] = None
    changes: Optional[Dict[str, Any]] = None
    old_values: Optional[Dict[str, Any]] = None
    new_values: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    status: str = "success"
    error_message: Optional[str] = None


# Configuration models


class ServiceConfig(BaseModel):
    """Service configuration."""
    max_concurrent_jobs: int = Field(default=10, ge=1, le=100)
    max_records_per_job: int = Field(default=1000000, ge=1)
    max_file_size: int = Field(default=1073741824, ge=1)  # 1GB
    job_timeout: int = Field(default=3600, ge=60, le=86400)  # 1 hour max
    cleanup_interval: int = Field(default=3600, ge=60, le=86400)
    retention_period: int = Field(default=2592000, ge=86400)  # 30 days
    enable_metrics: bool = True
    enable_tracing: bool = True
    enable_audit_logging: bool = True
    log_level: str = "INFO"
    timezone: str = "UTC"


class FeatureFlags(BaseModel):
    """Feature flags configuration."""
    enable_advanced_validation: bool = True
    enable_ml_quality_scoring: bool = False
    enable_auto_retry: bool = True
    enable_smart_scheduling: bool = False
    enable_predictive_scaling: bool = False
    enable_anomaly_detection: bool = False
    enable_data_lineage: bool = True
    enable_real_time_monitoring: bool = True
    enable_cost_optimization: bool = False


# Export all models
__all__ = [
    # Enums
    "DataSourceType",
    "DataFormat",
    "IngestionStatus",
    "ValidationStatus",
    "ProcessingStatus",
    "QualityLevel",
    "Priority",
    "Frequency",
    # Base models
    "BaseModelWithTimestamp",
    "BaseModelWithID",
    # Data source models
    "DataSourceConfig",
    "DataSource",
    # Ingestion job models
    "IngestionSchedule",
    "IngestionConfig",
    "IngestionJob",
    # Data record models
    "DataRecord",
    # Validation models
    "ValidationResult",
    "ValidationRule",
    "SchemaDefinition",
    # Transformation models
    "TransformationRule",
    "TransformationPipeline",
    # Enrichment models
    "EnrichmentConfig",
    "EnrichmentResult",
    # Quality check models
    "QualityCheck",
    "QualityReport",
    # Storage models
    "StorageConfig",
    "StorageResult",
    # Notification models
    "NotificationConfig",
    "NotificationMessage",
    # API request/response models
    "CreateDataSourceRequest",
    "UpdateDataSourceRequest",
    "CreateIngestionJobRequest",
    "UpdateIngestionJobRequest",
    "IngestDataRequest",
    "IngestDataResponse",
    "DataSourceResponse",
    "IngestionJobResponse",
    "JobListResponse",
    "DataSourceListResponse",
    "MetricsResponse",
    "HealthResponse",
    "ErrorResponse",
    "SuccessResponse",
    # Pagination models
    "PaginationParams",
    "PaginatedResponse",
    # Search and filter models
    "SearchParams",
    "SearchResult",
    # Export models
    "ExportRequest",
    "ExportResponse",
    # Statistics models
    "IngestionStatistics",
    "DataSourceStatistics",
    # Audit models
    "AuditLog",
    # Configuration models
    "ServiceConfig",
    "FeatureFlags",
]
