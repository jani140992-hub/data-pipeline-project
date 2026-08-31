"""
Configuration for the Monitoring and Logging Service.
This module handles all configuration settings for the monitoring service.
"""

from typing import Optional, Dict, Any, List
from functools import lru_cache
from pydantic import BaseSettings, Field


class MonitoringSettings(BaseSettings):
    """Monitoring service specific settings."""
    
    # Logging settings
    log_level: str = "INFO"
    log_format: str = "json"
    log_retention_days: int = Field(default=30, ge=1, le=365)
    max_log_size: int = Field(default=104857600, ge=1)  # 100MB
    
    # Metrics settings
    metrics_enabled: bool = True
    metrics_port: int = Field(default=9090, ge=1024, le=65535)
    metrics_interval: int = Field(default=15, ge=1, le=300)
    metrics_retention_days: int = Field(default=15, ge=1, le=365)
    
    # Tracing settings
    tracing_enabled: bool = True
    tracing_sample_rate: float = Field(default=0.1, ge=0.0, le=1.0)
    tracing_export_interval: int = Field(default=5, ge=1, le=60)
    
    # Alerting settings
    alerting_enabled: bool = True
    alert_evaluation_interval: int = Field(default=60, ge=10, le=600)
    alert_retention_days: int = Field(default=90, ge=1, le=365)
    
    # Storage settings
    storage_type: str = "local"
    storage_path: str = "./storage/monitoring"
    
    # Performance settings
    max_concurrent_queries: int = Field(default=10, ge=1, le=100)
    query_timeout: int = Field(default=30, ge=1, le=300)
    
    class Config:
        env_prefix = "MONITORING_"
        case_sensitive = False


@lru_cache()
def get_monitoring_config() -> MonitoringSettings:
    """
    Get cached monitoring settings instance.
    """
    return MonitoringSettings()


# Global settings instance
monitoring_settings = get_monitoring_config()
