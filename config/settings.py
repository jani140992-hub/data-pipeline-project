"""
Main configuration settings for the data pipeline project.
This module handles all environment-based configuration.
"""

import os
from pathlib import Path
from typing import Optional, List
from pydantic import BaseSettings, Field, validator
from functools import lru_cache


class BaseConfig(BaseSettings):
    """Base configuration class."""
    
    # Application Settings
    app_name: str = Field(default="data-pipeline-project", env="APP_NAME")
    app_env: str = Field(default="development", env="APP_ENV")
    app_debug: bool = Field(default=True, env="APP_DEBUG")
    app_version: str = Field(default="1.0.0", env="APP_VERSION")
    app_port: int = Field(default=8000, env="APP_PORT")
    app_host: str = Field(default="0.0.0.0", env="APP_HOST")
    
    # Project Paths
    project_root: Path = Field(default=Path(__file__).parent.parent)
    storage_path: Path = Field(default=Path("./storage"))
    log_path: Path = Field(default=Path("./logs"))
    temp_path: Path = Field(default=Path("./temp"))
    
    @validator("project_root", pre=True)
    def validate_project_root(cls, v):
        if isinstance(v, str):
            return Path(v)
        return v
    
    @validator("storage_path", "log_path", "temp_path", pre=True)
    def validate_paths(cls, v, values):
        if isinstance(v, str):
            path = Path(v)
        else:
            path = v
        if not path.is_absolute():
            path = values.get("project_root", Path.cwd()) / path
        return path
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


class DatabaseConfig(BaseConfig):
    """Database configuration."""
    
    # PostgreSQL Settings
    database_url: str = Field(
        default="postgresql://postgres:postgres@localhost:5432/data_pipeline",
        env="DATABASE_URL"
    )
    database_pool_size: int = Field(default=20, env="DATABASE_POOL_SIZE")
    database_max_overflow: int = Field(default=10, env="DATABASE_MAX_OVERFLOW")
    database_pool_timeout: int = Field(default=30, env="DATABASE_POOL_TIMEOUT")
    database_pool_recycle: int = Field(default=3600, env="DATABASE_POOL_RECYCLE")
    
    # MongoDB Settings
    mongodb_url: str = Field(
        default="mongodb://localhost:27017/data_pipeline",
        env="MONGODB_URL"
    )
    mongodb_database: str = Field(default="data_pipeline", env="MONGODB_DATABASE")
    
    # Redis Settings
    redis_url: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")
    redis_password: Optional[str] = Field(default=None, env="REDIS_PASSWORD")
    redis_db: int = Field(default=0, env="REDIS_DB")
    redis_max_connections: int = Field(default=50, env="REDIS_MAX_CONNECTIONS")


class MessageQueueConfig(BaseConfig):
    """Message queue configuration."""
    
    # Kafka Settings
    kafka_bootstrap_servers: str = Field(
        default="localhost:9092",
        env="KAFKA_BOOTSTRAP_SERVERS"
    )
    kafka_consumer_group: str = Field(
        default="data-pipeline-group",
        env="KAFKA_CONSUMER_GROUP"
    )
    kafka_auto_offset_reset: str = Field(default="earliest", env="KAFKA_AUTO_OFFSET_RESET")
    kafka_enable_auto_commit: bool = Field(default=True, env="KAFKA_ENABLE_AUTO_COMMIT")
    kafka_session_timeout_ms: int = Field(default=30000, env="KAFKA_SESSION_TIMEOUT_MS")
    kafka_heartbeat_interval_ms: int = Field(default=3000, env="KAFKA_HEARTBEAT_INTERVAL_MS")
    
    # RabbitMQ Settings
    rabbitmq_url: str = Field(
        default="amqp://guest:guest@localhost:5672/",
        env="RABBITMQ_URL"
    )
    rabbitmq_queue: str = Field(default="data-pipeline-queue", env="RABBITMQ_QUEUE")
    rabbitmq_exchange: str = Field(default="data-pipeline-exchange", env="RABBITMQ_EXCHANGE")


class SecurityConfig(BaseConfig):
    """Security configuration."""
    
    secret_key: str = Field(default="your-secret-key-here", env="SECRET_KEY")
    jwt_secret_key: str = Field(default="your-jwt-secret-key-here", env="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", env="JWT_ALGORITHM")
    jwt_expiration_hours: int = Field(default=24, env="JWT_EXPIRATION_HOURS")
    
    # Password Requirements
    password_min_length: int = Field(default=8, env="PASSWORD_MIN_LENGTH")
    password_require_uppercase: bool = Field(default=True, env="PASSWORD_REQUIRE_UPPERCASE")
    password_require_lowercase: bool = Field(default=True, env="PASSWORD_REQUIRE_LOWERCASE")
    password_require_numbers: bool = Field(default=True, env="PASSWORD_REQUIRE_NUMBERS")
    password_require_special: bool = Field(default=True, env="PASSWORD_REQUIRE_SPECIAL")


class LoggingConfig(BaseConfig):
    """Logging configuration."""
    
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_format: str = Field(default="json", env="LOG_FORMAT")
    log_file_path: Path = Field(default=Path("logs/app.log"), env="LOG_FILE_PATH")
    log_max_bytes: int = Field(default=10485760, env="LOG_MAX_BYTES")  # 10MB
    log_backup_count: int = Field(default=5, env="LOG_BACKUP_COUNT")
    log_rotation: str = Field(default="daily", env="LOG_ROTATION")
    
    @validator("log_file_path", pre=True)
    def validate_log_path(cls, v, values):
        if isinstance(v, str):
            path = Path(v)
        else:
            path = v
        if not path.is_absolute():
            path = values.get("log_path", Path("./logs")) / path.name
        return path


class MonitoringConfig(BaseConfig):
    """Monitoring configuration."""
    
    metrics_enabled: bool = Field(default=True, env="METRICS_ENABLED")
    metrics_port: int = Field(default=9090, env="METRICS_PORT")
    tracing_enabled: bool = Field(default=True, env="TRACING_ENABLED")
    tracing_sample_rate: float = Field(default=0.1, env="TRACING_SAMPLE_RATE")
    health_check_interval: int = Field(default=30, env="HEALTH_CHECK_INTERVAL")


class ProcessingConfig(BaseConfig):
    """Data processing configuration."""
    
    processing_batch_size: int = Field(default=1000, env="PROCESSING_BATCH_SIZE")
    processing_max_workers: int = Field(default=4, env="PROCESSING_MAX_WORKERS")
    processing_timeout: int = Field(default=300, env="PROCESSING_TIMEOUT")
    processing_retry_attempts: int = Field(default=3, env="PROCESSING_RETRY_ATTEMPTS")
    processing_retry_delay: int = Field(default=5, env="PROCESSING_RETRY_DELAY")


class IngestionConfig(BaseConfig):
    """Data ingestion configuration."""
    
    ingestion_max_file_size: int = Field(default=104857600, env="INGESTION_MAX_FILE_SIZE")  # 100MB
    ingestion_allowed_extensions: List[str] = Field(
        default=["json", "csv", "xml", "xlsx", "parquet"],
        env="INGESTION_ALLOWED_EXTENSIONS"
    )
    ingestion_temp_dir: Path = Field(default=Path("/tmp/ingestion"), env="INGESTION_TEMP_DIR")
    ingestion_cleanup_interval: int = Field(default=3600, env="INGESTION_CLEANUP_INTERVAL")
    
    @validator("ingestion_allowed_extensions", pre=True)
    def parse_extensions(cls, v):
        if isinstance(v, str):
            return [ext.strip() for ext in v.split(",")]
        return v
    
    @validator("ingestion_temp_dir", pre=True)
    def validate_temp_dir(cls, v, values):
        if isinstance(v, str):
            path = Path(v)
        else:
            path = v
        if not path.is_absolute():
            path = values.get("temp_path", Path("./temp")) / path.name
        return path


class AnalyticsConfig(BaseConfig):
    """Analytics configuration."""
    
    analytics_cache_ttl: int = Field(default=300, env="ANALYTICS_CACHE_TTL")
    analytics_max_concurrent_queries: int = Field(default=10, env="ANALYTICS_MAX_CONCURRENT_QUERIES")
    analytics_query_timeout: int = Field(default=60, env="ANALYTICS_QUERY_TIMEOUT")
    analytics_history_retention_days: int = Field(default=90, env="ANALYTICS_HISTORY_RETENTION_DAYS")


class StorageConfig(BaseConfig):
    """Storage configuration."""
    
    storage_type: str = Field(default="local", env="STORAGE_TYPE")
    storage_path: Path = Field(default=Path("./storage"), env="STORAGE_PATH")
    storage_max_size: int = Field(default=10737418240, env="STORAGE_MAX_SIZE")  # 10GB
    storage_backup_enabled: bool = Field(default=True, env="STORAGE_BACKUP_ENABLED")
    storage_backup_interval: int = Field(default=86400, env="STORAGE_BACKUP_INTERVAL")
    
    # S3 Settings
    aws_access_key_id: Optional[str] = Field(default=None, env="AWS_ACCESS_KEY_ID")
    aws_secret_access_key: Optional[str] = Field(default=None, env="AWS_SECRET_ACCESS_KEY")
    aws_region: str = Field(default="us-east-1", env="AWS_REGION")
    aws_s3_bucket: Optional[str] = Field(default=None, env="AWS_S3_BUCKET")
    
    # GCS Settings
    google_cloud_project: Optional[str] = Field(default=None, env="GOOGLE_CLOUD_PROJECT")
    google_credentials_path: Optional[str] = Field(default=None, env="GOOGLE_CREDENTIALS_PATH")
    google_storage_bucket: Optional[str] = Field(default=None, env="GOOGLE_STORAGE_BUCKET")
    
    # Azure Settings
    azure_storage_account: Optional[str] = Field(default=None, env="AZURE_STORAGE_ACCOUNT")
    azure_storage_key: Optional[str] = Field(default=None, env="AZURE_STORAGE_KEY")
    azure_storage_container: Optional[str] = Field(default=None, env="AZURE_STORAGE_CONTAINER")
    
    @validator("storage_path", pre=True)
    def validate_storage_path(cls, v, values):
        if isinstance(v, str):
            path = Path(v)
        else:
            path = v
        if not path.is_absolute():
            path = values.get("project_root", Path.cwd()) / path
        return path


class APIConfig(BaseConfig):
    """API configuration."""
    
    api_rate_limit: int = Field(default=1000, env="API_RATE_LIMIT")
    api_timeout: int = Field(default=30, env="API_TIMEOUT")
    api_max_retries: int = Field(default=3, env="API_MAX_RETRIES")
    api_retry_delay: int = Field(default=1, env="API_RETRY_DELAY")


class NotificationConfig(BaseConfig):
    """Notification configuration."""
    
    # Email Settings
    smtp_host: str = Field(default="smtp.gmail.com", env="SMTP_HOST")
    smtp_port: int = Field(default=587, env="SMTP_PORT")
    smtp_username: Optional[str] = Field(default=None, env="SMTP_USERNAME")
    smtp_password: Optional[str] = Field(default=None, env="SMTP_PASSWORD")
    smtp_from_email: str = Field(default="noreply@datapipeline.com", env="SMTP_FROM_EMAIL")
    smtp_use_tls: bool = Field(default=True, env="SMTP_USE_TLS")
    
    # Slack Settings
    slack_webhook_url: Optional[str] = Field(default=None, env="SLACK_WEBHOOK_URL")
    slack_channel: str = Field(default="#data-pipeline", env="SLACK_CHANNEL")
    
    # PagerDuty Settings
    pagerduty_api_key: Optional[str] = Field(default=None, env="PAGERDUTY_API_KEY")
    pagerduty_service_key: Optional[str] = Field(default=None, env="PAGERDUTY_SERVICE_KEY")


class FeatureConfig(BaseConfig):
    """Feature flag configuration."""
    
    feature_ingestion_enabled: bool = Field(default=True, env="FEATURE_INGESTION_ENABLED")
    feature_processing_enabled: bool = Field(default=True, env="FEATURE_PROCESSING_ENABLED")
    feature_analytics_enabled: bool = Field(default=True, env="FEATURE_ANALYTICS_ENABLED")
    feature_monitoring_enabled: bool = Field(default=True, env="FEATURE_MONITORING_ENABLED")
    feature_ml_enabled: bool = Field(default=True, env="FEATURE_ML_ENABLED")
    feature_realtime_enabled: bool = Field(default=True, env="FEATURE_REALTIME_ENABLED")


class PerformanceConfig(BaseConfig):
    """Performance configuration."""
    
    cache_enabled: bool = Field(default=True, env="CACHE_ENABLED")
    cache_ttl: int = Field(default=300, env="CACHE_TTL")
    cache_max_size: int = Field(default=10000, env="CACHE_MAX_SIZE")
    connection_pool_enabled: bool = Field(default=True, env="CONNECTION_POOL_ENABLED")
    async_enabled: bool = Field(default=True, env="ASYNC_ENABLED")


class SparkConfig(BaseConfig):
    """Apache Spark configuration."""
    
    spark_master: str = Field(default="local[*]", env="SPARK_MASTER")
    spark_app_name: str = Field(default="data-pipeline", env="SPARK_APP_NAME")
    spark_executor_memory: str = Field(default="2g", env="SPARK_EXECUTOR_MEMORY")
    spark_driver_memory: str = Field(default="1g", env="SPARK_DRIVER_MEMORY")
    spark_executor_cores: int = Field(default=2, env="SPARK_EXECUTOR_CORES")


class AirflowConfig(BaseConfig):
    """Apache Airflow configuration."""
    
    airflow_home: Path = Field(default=Path("./airflow"), env="AIRFLOW_HOME")
    airflow_dag_folder: Path = Field(default=Path("./dags"), env="AIRFLOW_DAG_FOLDER")
    airflow_executor: str = Field(default="LocalExecutor", env="AIRFLOW_EXECUTOR")
    airflow_sql_alchemy_conn: str = Field(
        default="postgresql://postgres:postgres@localhost:5432/airflow",
        env="AIRFLOW_SQL_ALCHEMY_CONN"
    )
    
    @validator("airflow_home", "airflow_dag_folder", pre=True)
    def validate_airflow_paths(cls, v, values):
        if isinstance(v, str):
            path = Path(v)
        else:
            path = v
        if not path.is_absolute():
            path = values.get("project_root", Path.cwd()) / path
        return path


class Settings(
    BaseConfig,
    DatabaseConfig,
    MessageQueueConfig,
    SecurityConfig,
    LoggingConfig,
    MonitoringConfig,
    ProcessingConfig,
    IngestionConfig,
    AnalyticsConfig,
    StorageConfig,
    APIConfig,
    NotificationConfig,
    FeatureConfig,
    PerformanceConfig,
    SparkConfig,
    AirflowConfig
):
    """Main settings class that combines all configuration sections."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._create_directories()
    
    def _create_directories(self):
        """Create necessary directories if they don't exist."""
        directories = [
            self.storage_path,
            self.log_path,
            self.temp_path,
            self.ingestion_temp_dir,
            self.airflow_home,
            self.airflow_dag_folder,
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.app_env == "development"
    
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.app_env == "production"
    
    def is_testing(self) -> bool:
        """Check if running in testing mode."""
        return self.app_env == "testing"


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    This function is called throughout the application to access configuration.
    """
    return Settings()


# Global settings instance
settings = get_settings()
