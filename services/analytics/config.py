"""
Configuration for the Analytics Dashboard Service.
This module handles all configuration settings for the analytics service.
"""

from typing import Optional, Dict, Any, List
from functools import lru_cache
from pydantic import BaseSettings, Field
from config.settings import get_settings


class AnalyticsSettings(BaseSettings):
    """Analytics service specific settings."""
    
    # Dashboard settings
    max_dashboards_per_user: int = Field(default=50, ge=1, le=500)
    max_widgets_per_dashboard: int = Field(default=20, ge=1, le=100)
    dashboard_refresh_interval: int = Field(default=300, ge=10, le=3600)
    
    # Query settings
    max_query_timeout: int = Field(default=120, ge=10, le=600)
    max_query_rows: int = Field(default=100000, ge=1, le=1000000)
    query_cache_enabled: bool = True
    query_cache_ttl: int = Field(default=600, ge=0, le=86400)
    
    # Report settings
    max_reports_per_user: int = Field(default=100, ge=1, le=1000)
    report_generation_timeout: int = Field(default=300, ge=30, le=1800)
    export_timeout: int = Field(default=180, ge=10, le=600)
    
    # Alert settings
    max_alerts_per_user: int = Field(default=50, ge=1, le=500)
    alert_cooldown: int = Field(default=300, ge=0, le=3600)
    alert_retention_days: int = Field(default=90, ge=1, le=365)
    
    # Visualization settings
    chart_cache_enabled: bool = True
    chart_cache_ttl: int = Field(default=3600, ge=0, le=86400)
    max_chart_points: int = Field(default=10000, ge=100, le=100000)
    
    # Data source settings
    max_data_sources: int = Field(default=20, ge=1, le=100)
    connection_pool_size: int = Field(default=10, ge=1, le=50)
    connection_timeout: int = Field(default=30, ge=1, le=120)
    
    # Storage settings
    storage_type: str = "local"
    storage_path: str = "./storage/analytics"
    export_storage_path: str = "./storage/analytics/exports"
    
    # Sharing settings
    sharing_enabled: bool = True
    public_sharing_enabled: bool = False
    embed_enabled: bool = True
    share_link_expiry_days: int = Field(default=30, ge=1, le=365)
    
    # Monitoring settings
    monitoring_enabled: bool = True
    metrics_interval: int = Field(default=60, ge=10, le=3600)
    performance_tracking: bool = True
    
    # Logging settings
    log_level: str = "INFO"
    log_queries: bool = True
    log_exports: bool = True
    
    class Config:
        env_prefix = "ANALYTICS_"
        case_sensitive = False


@lru_cache()
def get_analytics_config() -> AnalyticsSettings:
    """
    Get cached analytics settings instance.
    """
    return AnalyticsSettings()


# Global settings instance
analytics_settings = get_analytics_config()
