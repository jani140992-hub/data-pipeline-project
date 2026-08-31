"""
Data models for the Data Processing Engine.
This module defines all the data models used throughout the processing service.
"""

from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Union, Literal, Callable, TypeVar, Generic
from enum import Enum
from pydantic import BaseModel, Field, validator, constr, HttpUrl
from decimal import Decimal
import uuid
import json
import numpy as np
import pandas as pd

# Type variables
T = TypeVar('T')

# Enums for various processing types and statuses


class ProcessingStatus(str, Enum):
    """Status of processing jobs."""
    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"
    RETRYING = "retrying"
    TIMEOUT = "timeout"
    VALIDATING = "validating"
    TRANSFORMING = "transforming"
    ENRICHING = "enriching"
    AGGREGATING = "aggregating"
    FILTERING = "filtering"
    JOINING = "joining"
    SORTING = "sorting"
    GROUPING = "grouping"
    PIVOTING = "pivoting"
    WINDOWING = "windowing"
    ML_PROCESSING = "ml_processing"
    FINALIZING = "finalizing"


class TransformationType(str, Enum):
    """Types of data transformations."""
    MAP = "map"
    FILTER = "filter"
    AGGREGATE = "aggregate"
    JOIN = "join"
    SPLIT = "split"
    MERGE = "merge"
    SORT = "sort"
    GROUP = "group"
    PIVOT = "pivot"
    WINDOW = "window"
    NORMALIZE = "normalize"
    STANDARDIZE = "standardize"
    ENCODE = "encode"
    DECODE = "decode"
    EXTRACT = "extract"
    PARSE = "parse"
    FORMAT = "format"
    CALCULATE = "calculate"
    DERIVE = "derive"
    CLEAN = "clean"
    DEDUPLICATE = "deduplicate"
    FILL = "fill"
    REPLACE = "replace"
    RENAME = "rename"
    CAST = "cast"
    RESHAPE = "reshape"
    TRANSPOSE = "transpose"
    UNPIVOT = "unpivot"
    FLATTEN = "flatten"
    NEST = "nest"
    EXPLODE = "explode"
    SAMPLE = "sample"
    STRATIFY = "stratify"
    BALANCE = "balance"
    BIN = "bin"
    DISCRETIZE = "discretize"
    OUTLIER_DETECT = "outlier_detect"
    OUTLIER_HANDLE = "outlier_handle"
    MISSING_HANDLE = "missing_handle"
    TYPE_CONVERT = "type_convert"
    VALIDATE = "validate"
    ENRICH = "enrich"
    GEOCODE = "geocode"
    TIMEZONE = "timezone"
    LOCALIZE = "localize"
    CURRENCY_CONVERT = "currency_convert"
    UNIT_CONVERT = "unit_convert"
    TEXT_PROCESS = "text_process"
    NLP_PROCESS = "nlp_process"
    IMAGE_PROCESS = "image_process"
    AUDIO_PROCESS = "audio_process"
    VIDEO_PROCESS = "video_process"
    CUSTOM = "custom"


class ValidationType(str, Enum):
    """Types of data validation."""
    SCHEMA = "schema"
    TYPE = "type"
    RANGE = "range"
    PATTERN = "pattern"
    LENGTH = "length"
    REQUIRED = "required"
    UNIQUE = "unique"
    REFERENCE = "reference"
    BUSINESS_RULE = "business_rule"
    CONSISTENCY = "consistency"
    COMPLETENESS = "completeness"
    ACCURACY = "accuracy"
    TIMELINESS = "timeliness"
    INTEGRITY = "integrity"
    FORMAT = "format"
    ENUM = "enum"
    CROSS_FIELD = "cross_field"
    CUSTOM = "custom"


class EnrichmentType(str, Enum):
    """Types of data enrichment."""
    LOOKUP = "lookup"
    API = "api"
    DATABASE = "database"
    CALCULATION = "calculation"
    DERIVATION = "derivation"
    GEOCODING = "geocoding"
    REVERSE_GEOCODING = "reverse_geocoding"
    GEO_ENRICHMENT = "geo_enrichment"
    TIME_ENRICHMENT = "time_enrichment"
    CURRENCY_ENRICHMENT = "currency_enrichment"
    CATEGORICAL_ENRICHMENT = "categorical_enrichment"
    TEXT_ENRICHMENT = "text_enrichment"
    NLP_ENRICHMENT = "nlp_enrichment"
    SENTIMENT = "sentiment"
    ENTITY_EXTRACTION = "entity_extraction"
    KEYWORD_EXTRACTION = "keyword_extraction"
    TOPIC_MODELING = "topic_modeling"
    ML_PREDICTION = "ml_prediction"
    ML_CLASSIFICATION = "ml_classification"
    ML_REGRESSION = "ml_regression"
    ML_CLUSTERING = "ml_clustering"
    ANOMALY_DETECTION = "anomaly_detection"
    RECOMMENDATION = "recommendation"
    PERSONALIZATION = "personalization"
    SCORE = "score"
    RANK = "rank"
    CLASSIFY = "classify"
    TAG = "tag"
    CUSTOM = "custom"


class AggregationType(str, Enum):
    """Types of data aggregation."""
    SUM = "sum"
    AVERAGE = "average"
    MEAN = "mean"
    MEDIAN = "median"
    MODE = "mode"
    COUNT = "count"
    DISTINCT_COUNT = "distinct_count"
    MIN = "min"
    MAX = "max"
    STD_DEV = "std_dev"
    VARIANCE = "variance"
    PERCENTILE = "percentile"
    QUARTILE = "quartile"
    RANGE = "range"
    INTERQUARTILE_RANGE = "interquartile_range"
    SKEWNESS = "skewness"
    KURTOSIS = "kurtosis"
    FIRST = "first"
    LAST = "last"
    CONCAT = "concat"
    LIST = "list"
    SET = "set"
    ARRAY_AGG = "array_agg"
    STRING_AGG = "string_agg"
    BITWISE_AND = "bitwise_and"
    BITWISE_OR = "bitwise_or"
    BITWISE_XOR = "bitwise_xor"
    CUSTOM = "custom"


class JoinType(str, Enum):
    """Types of data joins."""
    INNER = "inner"
    LEFT = "left"
    RIGHT = "right"
    FULL = "full"
    CROSS = "cross"
    LEFT_SEMI = "left_semi"
    LEFT_ANTI = "left_anti"
    RIGHT_SEMI = "right_semi"
    RIGHT_ANTI = "right_anti"
    SELF = "self"
    NATURAL = "natural"
    FUZZY = "fuzzy"
    TEMPORAL = "temporal"
    SPATIAL = "spatial"
    HIERARCHICAL = "hierarchical"
    CUSTOM = "custom"


class FilterOperator(str, Enum):
    """Filter operators."""
    EQUAL = "equal"
    NOT_EQUAL = "not_equal"
    GREATER_THAN = "greater_than"
    GREATER_THAN_OR_EQUAL = "greater_than_or_equal"
    LESS_THAN = "less_than"
    LESS_THAN_OR_EQUAL = "less_than_or_equal"
    IN = "in"
    NOT_IN = "not_in"
    BETWEEN = "between"
    NOT_BETWEEN = "not_between"
    LIKE = "like"
    NOT_LIKE = "not_like"
    ILIKE = "ilike"
    NOT_ILIKE = "not_ilike"
    IS_NULL = "is_null"
    IS_NOT_NULL = "is_not_null"
    REGEX = "regex"
    NOT_REGEX = "not_regex"
    CONTAINS = "contains"
    NOT_CONTAINS = "not_contains"
    STARTS_WITH = "starts_with"
    ENDS_WITH = "ends_with"
    CUSTOM = "custom"


class SortOrder(str, Enum):
    """Sort order options."""
    ASC = "asc"
    DESC = "desc"
    ASCENDING = "ascending"
    DESCENDING = "descending"
    NATURAL = "natural"
    CUSTOM = "custom"


class WindowType(str, Enum):
    """Types of window operations."""
    ROLLING = "rolling"
    EXPANDING = "expanding"
    CUMULATIVE = "cumulative"
    TIME = "time"
    GROUP = "group"
    PARTITION = "partition"
    CUSTOM = "custom"


class MLModelType(str, Enum):
    """Types of ML models."""
    CLASSIFICATION = "classification"
    REGRESSION = "regression"
    CLUSTERING = "clustering"
    DIMENSIONALITY_REDUCTION = "dimensionality_reduction"
    ANOMALY_DETECTION = "anomaly_detection"
    TIME_SERIES = "time_series"
    RECOMMENDATION = "recommendation"
    NLP = "nlp"
    COMPUTER_VISION = "computer_vision"
    REINFORCEMENT_LEARNING = "reinforcement_learning"
    DEEP_LEARNING = "deep_learning"
    ENSEMBLE = "ensemble"
    CUSTOM = "custom"


class DataType(str, Enum):
    """Data types."""
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    DATE = "date"
    DATETIME = "datetime"
    TIME = "time"
    TIMESTAMP = "timestamp"
    JSON = "json"
    ARRAY = "array"
    OBJECT = "object"
    BINARY = "binary"
    GEOPOINT = "geopoint"
    GEOPOLYGON = "geopolygon"
    UUID = "uuid"
    EMAIL = "email"
    URL = "url"
    PHONE = "phone"
    CURRENCY = "currency"
    PERCENTAGE = "percentage"
    CUSTOM = "custom"


class Priority(str, Enum):
    """Job priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ExecutionMode(str, Enum):
    """Execution modes."""
    SYNC = "sync"
    ASYNC = "async"
    BATCH = "batch"
    STREAM = "stream"
    PARALLEL = "parallel"
    DISTRIBUTED = "distributed"
    SERVERLESS = "serverless"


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


# Processing job models


class ProcessingConfig(BaseModel):
    """Configuration for a processing job."""
    execution_mode: ExecutionMode = ExecutionMode.ASYNC
    priority: Priority = Priority.MEDIUM
    timeout: int = Field(default=300, ge=1, le=3600)
    max_retries: int = Field(default=3, ge=0, le=10)
    retry_delay: int = Field(default=5, ge=0, le=60)
    parallelism: int = Field(default=1, ge=1, le=100)
    batch_size: int = Field(default=1000, ge=1, le=100000)
    chunk_size: int = Field(default=100, ge=1, le=10000)
    memory_limit: Optional[int] = Field(default=None, ge=1)
    cpu_limit: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    enable_caching: bool = True
    cache_ttl: int = Field(default=3600, ge=0, le=86400)
    enable_monitoring: bool = True
    enable_logging: bool = True
    log_level: str = "INFO"
    enable_profiling: bool = False
    checkpoint_enabled: bool = False
    checkpoint_interval: int = Field(default=60, ge=10, le=3600)
    output_format: str = "json"
    compression: Optional[str] = None
    encryption: Optional[Dict[str, Any]] = None


class ProcessingJob(BaseModelWithID):
    """Processing job model."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    config: ProcessingConfig = Field(default_factory=ProcessingConfig)
    status: ProcessingStatus = ProcessingStatus.PENDING
    progress: float = Field(default=0.0, ge=0.0, le=100.0)
    input_data: Optional[Union[Dict[str, Any], List[Dict[str, Any]], str]] = None
    input_source: Optional[str] = None
    input_format: Optional[str] = None
    output_data: Optional[Union[Dict[str, Any], List[Dict[str, Any]], str]] = None
    output_destination: Optional[str] = None
    output_format: Optional[str] = None
    pipeline: Optional[List[Dict[str, Any]]] = None
    transformations: List[Dict[str, Any]] = Field(default_factory=list)
    validations: List[Dict[str, Any]] = Field(default_factory=list)
    enrichments: List[Dict[str, Any]] = Field(default_factory=list)
    aggregations: List[Dict[str, Any]] = Field(default_factory=list)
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
    checkpoint_data: Optional[Dict[str, Any]] = None
    last_checkpoint_at: Optional[datetime] = None
    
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
    def is_running(self) -> bool:
        """Check if job is currently running."""
        return self.status == ProcessingStatus.RUNNING
    
    @property
    def is_completed(self) -> bool:
        """Check if job is completed."""
        return self.status == ProcessingStatus.COMPLETED
    
    @property
    def is_failed(self) -> bool:
        """Check if job has failed."""
        return self.status == ProcessingStatus.FAILED


class ProcessingResult(BaseModel):
    """Result of a processing operation."""
    success: bool
    job_id: str
    status: ProcessingStatus
    data: Optional[Union[Dict[str, Any], List[Dict[str, Any]]]] = None
    records_processed: int = Field(default=0, ge=0)
    records_output: int = Field(default=0, ge=0)
    bytes_processed: int = Field(default=0, ge=0)
    processing_time: float = Field(default=0.0, ge=0.0)
    error_message: Optional[str] = None
    warnings: List[str] = Field(default_factory=list)
    metrics: Dict[str, Any] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)


# Transformation models


class TransformationRule(BaseModel):
    """Data transformation rule."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    transformation_type: TransformationType
    source_field: Optional[str] = None
    target_field: Optional[str] = None
    parameters: Dict[str, Any] = Field(default_factory=dict)
    condition: Optional[str] = None
    order: int = Field(default=0, ge=0)
    enabled: bool = True
    validate_output: bool = False
    error_handling: str = "log"  # log, skip, fail
    fallback_value: Optional[Any] = None


class TransformationResult(BaseModel):
    """Result of a transformation operation."""
    success: bool
    transformation_type: TransformationType
    input_records: int = Field(default=0, ge=0)
    output_records: int = Field(default=0, ge=0)
    transformed_records: int = Field(default=0, ge=0)
    failed_records: int = Field(default=0, ge=0)
    skipped_records: int = Field(default=0, ge=0)
    processing_time: float = Field(default=0.0, ge=0.0)
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    metrics: Dict[str, Any] = Field(default_factory=dict)


# Validation models


class ValidationRule(BaseModel):
    """Data validation rule."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    validation_type: ValidationType
    field: Optional[str] = None
    parameters: Dict[str, Any] = Field(default_factory=dict)
    severity: str = "error"  # error, warning, info
    enabled: bool = True
    stop_on_failure: bool = False
    error_message: Optional[str] = None


class ValidationResult(BaseModel):
    """Result of data validation."""
    is_valid: bool
    validation_type: ValidationType
    total_records: int = Field(default=0, ge=0)
    valid_records: int = Field(default=0, ge=0)
    invalid_records: int = Field(default=0, ge=0)
    skipped_records: int = Field(default=0, ge=0)
    errors: List[Dict[str, Any]] = Field(default_factory=list)
    warnings: List[Dict[str, Any]] = Field(default_factory=list)
    score: float = Field(default=0.0, ge=0.0, le=1.0)
    details: Dict[str, Any] = Field(default_factory=dict)
    validated_at: datetime = Field(default_factory=datetime.utcnow)
    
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


# Enrichment models


class EnrichmentConfig(BaseModel):
    """Data enrichment configuration."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    enrichment_type: EnrichmentType
    source: str  # api, database, file, calculation, etc.
    parameters: Dict[str, Any] = Field(default_factory=dict)
    field_mappings: Dict[str, str] = Field(default_factory=dict)
    target_fields: List[str] = Field(default_factory=list)
    cache_enabled: bool = True
    cache_ttl: int = Field(default=3600, ge=0)
    fallback_enabled: bool = False
    fallback_value: Optional[Any] = None
    batch_enabled: bool = False
    batch_size: int = Field(default=100, ge=1, le=1000)
    async_enabled: bool = False
    timeout: int = Field(default=30, ge=1, le=300)


class EnrichmentResult(BaseModel):
    """Result of data enrichment."""
    success: bool
    enrichment_type: EnrichmentType
    total_records: int = Field(default=0, ge=0)
    enriched_records: int = Field(default=0, ge=0)
    failed_records: int = Field(default=0, ge=0)
    skipped_records: int = Field(default=0, ge=0)
    cache_hits: int = Field(default=0, ge=0)
    cache_misses: int = Field(default=0, ge=0)
    processing_time: float = Field(default=0.0, ge=0.0)
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    metrics: Dict[str, Any] = Field(default_factory=dict)


# Aggregation models


class AggregationRule(BaseModel):
    """Data aggregation rule."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    aggregation_type: AggregationType
    field: Optional[str] = None
    group_by: List[str] = Field(default_factory=list)
    parameters: Dict[str, Any] = Field(default_factory=dict)
    alias: Optional[str] = None
    distinct: bool = False
    filter: Optional[str] = None
    order_by: Optional[List[str]] = None
    having: Optional[str] = None


class AggregationResult(BaseModel):
    """Result of data aggregation."""
    success: bool
    aggregation_type: AggregationType
    input_records: int = Field(default=0, ge=0)
    output_records: int = Field(default=0, ge=0)
    groups: int = Field(default=0, ge=0)
    processing_time: float = Field(default=0.0, ge=0.0)
    results: List[Dict[str, Any]] = Field(default_factory=list)
    metrics: Dict[str, Any] = Field(default_factory=dict)


# Join models


class JoinConfig(BaseModel):
    """Data join configuration."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    join_type: JoinType
    left_source: str
    right_source: str
    left_key: str
    right_key: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    select_fields: Optional[List[str]] = None
    alias: Optional[str] = None
    condition: Optional[str] = None


class JoinResult(BaseModel):
    """Result of data join operation."""
    success: bool
    join_type: JoinType
    left_records: int = Field(default=0, ge=0)
    right_records: int = Field(default=0, ge=0)
    output_records: int = Field(default=0, ge=0)
    processing_time: float = Field(default=0.0, ge=0.0)
    results: List[Dict[str, Any]] = Field(default_factory=list)
    metrics: Dict[str, Any] = Field(default_factory=dict)


# Filter models


class FilterRule(BaseModel):
    """Data filter rule."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    field: str
    operator: FilterOperator
    value: Any
    parameters: Dict[str, Any] = Field(default_factory=dict)
    logic: str = "and"  # and, or
    enabled: bool = True


class FilterResult(BaseModel):
    """Result of data filtering."""
    success: bool
    input_records: int = Field(default=0, ge=0)
    output_records: int = Field(default=0, ge=0)
    filtered_records: int = Field(default=0, ge=0)
    processing_time: float = Field(default=0.0, ge=0.0)
    results: List[Dict[str, Any]] = Field(default_factory=list)


# Sort models


class SortRule(BaseModel):
    """Data sort rule."""
    field: str
    order: SortOrder = SortOrder.ASC
    null_position: str = "last"  # first, last
    custom_comparator: Optional[str] = None
    locale: Optional[str] = None


class SortResult(BaseModel):
    """Result of data sorting."""
    success: bool
    input_records: int = Field(default=0, ge=0)
    output_records: int = Field(default=0, ge=0)
    processing_time: float = Field(default=0.0, ge=0.0)
    results: List[Dict[str, Any]] = Field(default_factory=list)


# Group models


class GroupConfig(BaseModel):
    """Data grouping configuration."""
    group_by: List[str]
    aggregations: List[Dict[str, Any]]
    having: Optional[str] = None
    order_by: Optional[List[str]] = None
    parameters: Dict[str, Any] = Field(default_factory=dict)


class GroupResult(BaseModel):
    """Result of data grouping."""
    success: bool
    input_records: int = Field(default=0, ge=0)
    output_records: int = Field(default=0, ge=0)
    groups: int = Field(default=0, ge=0)
    processing_time: float = Field(default=0.0, ge=0.0)
    results: List[Dict[str, Any]] = Field(default_factory=list)


# Pivot models


class PivotConfig(BaseModel):
    """Data pivot configuration."""
    index: List[str]
    columns: List[str]
    values: List[str]
    aggfunc: str = "sum"
    fill_value: Optional[Any] = None
    margins: bool = False
    margins_name: str = "All"
    dropna: bool = True
    parameters: Dict[str, Any] = Field(default_factory=dict)


class PivotResult(BaseModel):
    """Result of data pivoting."""
    success: bool
    input_records: int = Field(default=0, ge=0)
    output_records: int = Field(default=0, ge=0)
    processing_time: float = Field(default=0.0, ge=0.0)
    results: List[Dict[str, Any]] = Field(default_factory=list)


# Window models


class WindowConfig(BaseModel):
    """Data window configuration."""
    window_type: WindowType
    window_size: int = Field(default=10, ge=1)
    min_periods: Optional[int] = None
    center: bool = False
    win_type: Optional[str] = None
    on: Optional[str] = None
    axis: int = Field(default=0)
    closed: Optional[str] = None
    parameters: Dict[str, Any] = Field(default_factory=dict)


class WindowResult(BaseModel):
    """Result of window operation."""
    success: bool
    window_type: WindowType
    input_records: int = Field(default=0, ge=0)
    output_records: int = Field(default=0, ge=0)
    processing_time: float = Field(default=0.0, ge=0.0)
    results: List[Dict[str, Any]] = Field(default_factory=list)


# ML models


class MLModelConfig(BaseModel):
    """Machine learning model configuration."""
    name: constr(min_length=1, max_length=255)
    model_type: MLModelType
    algorithm: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    features: List[str] = Field(default_factory=list)
    target: Optional[str] = None
    hyperparameters: Dict[str, Any] = Field(default_factory=dict)
    training_config: Optional[Dict[str, Any]] = None
    validation_config: Optional[Dict[str, Any]] = None
    deployment_config: Optional[Dict[str, Any]] = None


class MLModelResult(BaseModel):
    """Result of ML model operation."""
    success: bool
    model_type: MLModelType
    operation: str  # train, predict, evaluate, etc.
    predictions: Optional[List[Any]] = None
    probabilities: Optional[List[List[float]]] = None
    accuracy: Optional[float] = None
    precision: Optional[float] = None
    recall: Optional[float] = None
    f1_score: Optional[float] = None
    confusion_matrix: Optional[List[List[int]]] = None
    feature_importance: Optional[Dict[str, float]] = None
    training_time: Optional[float] = None
    inference_time: Optional[float] = None
    metrics: Dict[str, Any] = Field(default_factory=dict)


class AnomalyDetectionResult(BaseModel):
    """Result of anomaly detection."""
    success: bool
    total_records: int = Field(default=0, ge=0)
    anomalies_detected: int = Field(default=0, ge=0)
    anomaly_scores: List[float] = Field(default_factory=list)
    threshold: float = Field(default=0.0)
    processing_time: float = Field(default=0.0, ge=0.0)
    anomalies: List[Dict[str, Any]] = Field(default_factory=list)
    metrics: Dict[str, Any] = Field(default_factory=dict)


class TimeSeriesResult(BaseModel):
    """Result of time series analysis."""
    success: bool
    operation: str  # forecast, decompose, etc.
    forecasts: Optional[List[float]] = None
    confidence_intervals: Optional[List[List[float]]] = None
    trend: Optional[List[float]] = None
    seasonal: Optional[List[float]] = None
    residual: Optional[List[float]] = None
    metrics: Dict[str, Any] = Field(default_factory=dict)
    processing_time: float = Field(default=0.0, ge=0.0)


# Data quality models


class DataQualityReport(BaseModel):
    """Data quality report."""
    overall_score: float = Field(default=0.0, ge=0.0, le=1.0)
    completeness_score: float = Field(default=0.0, ge=0.0, le=1.0)
    accuracy_score: float = Field(default=0.0, ge=0.0, le=1.0)
    consistency_score: float = Field(default=0.0, ge=0.0, le=1.0)
    timeliness_score: float = Field(default=0.0, ge=0.0, le=1.0)
    validity_score: float = Field(default=0.0, ge=0.0, le=1.0)
    uniqueness_score: float = Field(default=0.0, ge=0.0, le=1.0)
    integrity_score: float = Field(default=0.0, ge=0.0, le=1.0)
    total_records: int = Field(default=0, ge=0)
    valid_records: int = Field(default=0, ge=0)
    invalid_records: int = Field(default=0, ge=0)
    duplicate_records: int = Field(default=0, ge=0)
    missing_values: Dict[str, int] = Field(default_factory=dict)
    outlier_count: int = Field(default=0, ge=0)
    issues: List[Dict[str, Any]] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    generated_at: datetime = Field(default_factory=datetime.utcnow)


# Performance models


class PerformanceMetrics(BaseModel):
    """Performance metrics."""
    total_jobs: int = Field(default=0, ge=0)
    completed_jobs: int = Field(default=0, ge=0)
    failed_jobs: int = Field(default=0, ge=0)
    average_processing_time: float = Field(default=0.0, ge=0.0)
    min_processing_time: float = Field(default=0.0, ge=0.0)
    max_processing_time: float = Field(default=0.0, ge=0.0)
    total_records_processed: int = Field(default=0, ge=0)
    records_per_second: float = Field(default=0.0, ge=0.0)
    success_rate: float = Field(default=0.0, ge=0.0, le=100.0)
    error_rate: float = Field(default=0.0, ge=0.0, le=100.0)
    throughput: float = Field(default=0.0, ge=0.0)
    latency: Dict[str, float] = Field(default_factory=dict)
    resource_usage: Dict[str, Any] = Field(default_factory=dict)


class ResourceUsage(BaseModel):
    """Resource usage metrics."""
    cpu_percent: float = Field(default=0.0, ge=0.0, le=100.0)
    memory_percent: float = Field(default=0.0, ge=0.0, le=100.0)
    memory_used: int = Field(default=0, ge=0)
    memory_available: int = Field(default=0, ge=0)
    disk_percent: float = Field(default=0.0, ge=0.0, le=100.0)
    disk_used: int = Field(default=0, ge=0)
    disk_available: int = Field(default=0, ge=0)
    network_sent: int = Field(default=0, ge=0)
    network_received: int = Field(default=0, ge=0)
    gpu_percent: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    gpu_memory_used: Optional[int] = Field(default=None, ge=0)
    gpu_memory_total: Optional[int] = Field(default=None, ge=0)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ProcessingStatistics(BaseModel):
    """Processing statistics."""
    period_start: datetime
    period_end: datetime
    total_jobs: int = Field(default=0, ge=0)
    jobs_by_status: Dict[str, int] = Field(default_factory=dict)
    jobs_by_type: Dict[str, int] = Field(default_factory=dict)
    total_records: int = Field(default=0, ge=0)
    total_bytes: int = Field(default=0, ge=0)
    average_duration: float = Field(default=0.0, ge=0.0)
    peak_concurrent_jobs: int = Field(default=0, ge=0)
    error_details: List[Dict[str, Any]] = Field(default_factory=list)
    performance_trends: Dict[str, List[float]] = Field(default_factory=dict)


# API request/response models


class CreateProcessingJobRequest(BaseModel):
    """Request to create a processing job."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    config: Optional[ProcessingConfig] = None
    input_data: Optional[Union[Dict[str, Any], List[Dict[str, Any]], str]] = None
    input_source: Optional[str] = None
    input_format: Optional[str] = None
    output_destination: Optional[str] = None
    output_format: Optional[str] = None
    pipeline: Optional[List[Dict[str, Any]]] = None
    transformations: Optional[List[Dict[str, Any]]] = None
    validations: Optional[List[Dict[str, Any]]] = None
    enrichments: Optional[List[Dict[str, Any]]] = None
    aggregations: Optional[List[Dict[str, Any]]] = None
    tags: List[str] = Field(default_factory=list)
    created_by: Optional[str] = None
    assigned_to: Optional[str] = None


class UpdateProcessingJobRequest(BaseModel):
    """Request to update a processing job."""
    name: Optional[constr(min_length=1, max_length=255)] = None
    description: Optional[str] = None
    config: Optional[ProcessingConfig] = None
    output_destination: Optional[str] = None
    output_format: Optional[str] = None
    pipeline: Optional[List[Dict[str, Any]]] = None
    transformations: Optional[List[Dict[str, Any]]] = None
    validations: Optional[List[Dict[str, Any]]] = None
    enrichments: Optional[List[Dict[str, Any]]] = None
    aggregations: Optional[List[Dict[str, Any]]] = None
    tags: Optional[List[str]] = None
    assigned_to: Optional[str] = None


class ProcessDataRequest(BaseModel):
    """Request to process data directly."""
    data: Union[Dict[str, Any], List[Dict[str, Any]], str]
    format: str = "json"
    transformations: Optional[List[Dict[str, Any]]] = None
    validations: Optional[List[Dict[str, Any]]] = None
    enrichments: Optional[List[Dict[str, Any]]] = None
    aggregations: Optional[List[Dict[str, Any]]] = None
    config: Optional[ProcessingConfig] = None
    async_processing: bool = False


class TransformDataRequest(BaseModel):
    """Request to transform data."""
    data: Union[Dict[str, Any], List[Dict[str, Any]], str]
    transformations: List[Dict[str, Any]]
    format: str = "json"
    validate_output: bool = True


class ValidateDataRequest(BaseModel):
    """Request to validate data."""
    data: Union[Dict[str, Any], List[Dict[str, Any]], str]
    validations: List[Dict[str, Any]]
    format: str = "json"
    schema: Optional[Dict[str, Any]] = None


class EnrichDataRequest(BaseModel):
    """Request to enrich data."""
    data: Union[Dict[str, Any], List[Dict[str, Any]], str]
    enrichments: List[Dict[str, Any]]
    format: str = "json"
    async_processing: bool = False


class AggregateDataRequest(BaseModel):
    """Request to aggregate data."""
    data: Union[Dict[str, Any], List[Dict[str, Any]], str]
    aggregations: List[Dict[str, Any]]
    format: str = "json"
    group_by: Optional[List[str]] = None


class FilterDataRequest(BaseModel):
    """Request to filter data."""
    data: Union[Dict[str, Any], List[Dict[str, Any]], str]
    filters: List[Dict[str, Any]]
    format: str = "json"


class SortDataRequest(BaseModel):
    """Request to sort data."""
    data: Union[Dict[str, Any], List[Dict[str, Any]], str]
    sort_rules: List[Dict[str, Any]]
    format: str = "json"


class JoinDataRequest(BaseModel):
    """Request to join data."""
    left_data: Union[Dict[str, Any], List[Dict[str, Any]], str]
    right_data: Union[Dict[str, Any], List[Dict[str, Any]], str]
    join_config: Dict[str, Any]
    left_format: str = "json"
    right_format: str = "json"


class MLModelRequest(BaseModel):
    """Request for ML model operation."""
    operation: str  # train, predict, evaluate
    model_config: Optional[MLModelConfig] = None
    model_id: Optional[str] = None
    data: Optional[Union[Dict[str, Any], List[Dict[str, Any]], str]] = None
    format: str = "json"
    parameters: Dict[str, Any] = Field(default_factory=dict)


class ProcessingJobResponse(BaseModel):
    """Response for processing job operations."""
    success: bool
    job: Optional[ProcessingJob] = None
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
    jobs: List[ProcessingJob] = Field(default_factory=list)
    total: int = Field(default=0, ge=0)
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    has_more: bool = False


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


# Export all models
__all__ = [
    # Enums
    "ProcessingStatus",
    "TransformationType",
    "ValidationType",
    "EnrichmentType",
    "AggregationType",
    "JoinType",
    "FilterOperator",
    "SortOrder",
    "WindowType",
    "MLModelType",
    "DataType",
    "Priority",
    "ExecutionMode",
    # Base models
    "BaseModelWithTimestamp",
    "BaseModelWithID",
    # Processing job models
    "ProcessingConfig",
    "ProcessingJob",
    "ProcessingResult",
    # Transformation models
    "TransformationRule",
    "TransformationResult",
    # Validation models
    "ValidationRule",
    "ValidationResult",
    # Enrichment models
    "EnrichmentConfig",
    "EnrichmentResult",
    # Aggregation models
    "AggregationRule",
    "AggregationResult",
    # Join models
    "JoinConfig",
    "JoinResult",
    # Filter models
    "FilterRule",
    "FilterResult",
    # Sort models
    "SortRule",
    "SortResult",
    # Group models
    "GroupConfig",
    "GroupResult",
    # Pivot models
    "PivotConfig",
    "PivotResult",
    # Window models
    "WindowConfig",
    "WindowResult",
    # ML models
    "MLModelConfig",
    "MLModelResult",
    "AnomalyDetectionResult",
    "TimeSeriesResult",
    # Data quality models
    "DataQualityReport",
    # Performance models
    "PerformanceMetrics",
    "ResourceUsage",
    "ProcessingStatistics",
    # API request/response models
    "CreateProcessingJobRequest",
    "UpdateProcessingJobRequest",
    "ProcessDataRequest",
    "TransformDataRequest",
    "ValidateDataRequest",
    "EnrichDataRequest",
    "AggregateDataRequest",
    "FilterDataRequest",
    "SortDataRequest",
    "JoinDataRequest",
    "MLModelRequest",
    "ProcessingJobResponse",
    "JobListResponse",
    "ErrorResponse",
    "SuccessResponse",
]
