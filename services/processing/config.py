"""
Configuration for the Data Processing Engine.
This module handles all configuration settings for the processing service.
"""

from typing import Optional, Dict, Any, List
from functools import lru_cache
from pydantic import BaseSettings, Field
from config.settings import get_settings

# Get base settings
base_settings = get_settings()


class ProcessingSettings(BaseSettings):
    """Processing service specific settings."""
    
    # Processing settings
    max_concurrent_jobs: int = Field(default=10, ge=1, le=100)
    max_records_per_job: int = Field(default=1000000, ge=1)
    job_timeout: int = Field(default=3600, ge=60, le=86400)
    batch_size: int = Field(default=1000, ge=1, le=10000)
    chunk_size: int = Field(default=100, ge=1, le=1000)
    
    # Memory settings
    memory_limit: Optional[int] = Field(default=None, ge=1)
    memory_warning_threshold: float = Field(default=0.8, ge=0.0, le=1.0)
    memory_critical_threshold: float = Field(default=0.9, ge=0.0, le=1.0)
    
    # CPU settings
    cpu_limit: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    max_workers: int = Field(default=4, ge=1, le=32)
    
    # Cache settings
    cache_enabled: bool = True
    cache_ttl: int = Field(default=3600, ge=0, le=86400)
    cache_max_size: int = Field(default=10000, ge=1)
    
    # Queue settings
    queue_max_size: int = Field(default=1000, ge=1)
    queue_retry_attempts: int = Field(default=3, ge=0, le=10)
    queue_retry_delay: int = Field(default=5, ge=0, le=60)
    
    # Storage settings
    storage_type: str = "local"
    storage_path: str = "./storage/processing"
    storage_compression: bool = False
    storage_encryption: bool = False
    
    # ML settings
    ml_enabled: bool = True
    ml_model_path: str = "./models"
    ml_gpu_enabled: bool = False
    ml_batch_size: int = Field(default=32, ge=1, le=512)
    
    # Monitoring settings
    monitoring_enabled: bool = True
    metrics_interval: int = Field(default=60, ge=10, le=3600)
    profiling_enabled: bool = False
    
    # Logging settings
    log_level: str = "INFO"
    log_queries: bool = False
    log_performance: bool = True
    
    class Config:
        env_prefix = "PROCESSING_"
        case_sensitive = False


@lru_cache()
def get_processing_config() -> ProcessingSettings:
    """
    Get cached processing settings instance.
    """
    return ProcessingSettings()


# Global settings instance
processing_settings = get_processing_config()
