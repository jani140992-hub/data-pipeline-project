"""
Data Ingestion Service
This service handles data ingestion from multiple sources including APIs, databases, files, and real-time streams.
"""

from .app import create_app
from .routes import ingestion_router
from .models import (
    IngestionJob,
    DataSource,
    DataRecord,
    IngestionConfig,
    ValidationResult,
    IngestionStatus,
    DataSourceType,
    DataFormat,
)
from .processors import (
    DataProcessor,
    JSONProcessor,
    CSVProcessor,
    XMLProcessor,
    ParquetProcessor,
    ExcelProcessor,
    StreamProcessor,
    BatchProcessor,
)
from .validators import (
    DataValidator,
    SchemaValidator,
    FormatValidator,
    QualityValidator,
)
from .ingestors import (
    DataIngestor,
    APIIngestor,
    DatabaseIngestor,
    FileIngestor,
    StreamIngestor,
    KafkaIngestor,
    RabbitMQIngestor,
    S3Ingestor,
    GCSIngestor,
    AzureIngestor,
)
from .utils import (
    parse_data_source,
    validate_data_format,
    transform_data,
    enrich_data,
    filter_data,
    aggregate_data,
    sort_data,
    paginate_data,
    export_data,
    import_data,
    batch_process,
    stream_process,
    parallel_process,
    async_process,
)
from .exceptions import (
    IngestionException,
    ValidationException,
    ProcessingException,
    StorageException,
    SourceException,
    FormatException,
    QualityException,
    TimeoutException,
    RateLimitException,
)
from .config import (
    IngestionSettings,
    get_ingestion_config,
)
from .monitoring import (
    IngestionMonitor,
    track_ingestion,
    monitor_performance,
    alert_on_failure,
    log_metrics,
)
from .storage import (
    DataStorage,
    LocalStorage,
    S3Storage,
    GCSStorage,
    AzureStorage,
    DatabaseStorage,
)
from .scheduler import (
    IngestionScheduler,
    schedule_job,
    cancel_job,
    list_jobs,
    get_job_status,
    pause_job,
    resume_job,
)

__all__ = [
    # App and routes
    "create_app",
    "ingestion_router",
    # Models
    "IngestionJob",
    "DataSource",
    "DataRecord",
    "IngestionConfig",
    "ValidationResult",
    "IngestionStatus",
    "DataSourceType",
    "DataFormat",
    # Processors
    "DataProcessor",
    "JSONProcessor",
    "CSVProcessor",
    "XMLProcessor",
    "ParquetProcessor",
    "ExcelProcessor",
    "StreamProcessor",
    "BatchProcessor",
    # Validators
    "DataValidator",
    "SchemaValidator",
    "FormatValidator",
    "QualityValidator",
    # Ingestors
    "DataIngestor",
    "APIIngestor",
    "DatabaseIngestor",
    "FileIngestor",
    "StreamIngestor",
    "KafkaIngestor",
    "RabbitMQIngestor",
    "S3Ingestor",
    "GCSIngestor",
    "AzureIngestor",
    # Utils
    "parse_data_source",
    "validate_data_format",
    "transform_data",
    "enrich_data",
    "filter_data",
    "aggregate_data",
    "sort_data",
    "paginate_data",
    "export_data",
    "import_data",
    "batch_process",
    "stream_process",
    "parallel_process",
    "async_process",
    # Exceptions
    "IngestionException",
    "ValidationException",
    "ProcessingException",
    "StorageException",
    "SourceException",
    "FormatException",
    "QualityException",
    "TimeoutException",
    "RateLimitException",
    # Config
    "IngestionSettings",
    "get_ingestion_config",
    # Monitoring
    "IngestionMonitor",
    "track_ingestion",
    "monitor_performance",
    "alert_on_failure",
    "log_metrics",
    # Storage
    "DataStorage",
    "LocalStorage",
    "S3Storage",
    "GCSStorage",
    "AzureStorage",
    "DatabaseStorage",
    # Scheduler
    "IngestionScheduler",
    "schedule_job",
    "cancel_job",
    "list_jobs",
    "get_job_status",
    "pause_job",
    "resume_job",
]
