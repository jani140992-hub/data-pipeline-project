"""
Data models for the Analytics Dashboard Service.
This module defines all the data models used throughout the analytics service.
"""

from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Union, Literal
from enum import Enum
from pydantic import BaseModel, Field, validator, constr
from decimal import Decimal
import uuid
import json

# Enums for various analytics types and statuses


class ChartType(str, Enum):
    """Types of charts."""
    LINE = "line"
    BAR = "bar"
    PIE = "pie"
    AREA = "area"
    SCATTER = "scatter"
    HISTOGRAM = "histogram"
    BOX_PLOT = "box_plot"
    VIOLIN = "violin"
    HEATMAP = "heatmap"
    TREEMAP = "treemap"
    SUNBURST = "sunburst"
    SANKEY = "sankey"
    NETWORK = "network"
    GEO_MAP = "geo_map"
    CHOROPLETH = "choropleth"
    FUNNEL = "funnel"
    GAUGE = "gauge"
    TABLE = "table"
    PIVOT_TABLE = "pivot_table"
    KPI = "kpi"
    INDICATOR = "indicator"
    SPARKLINE = "sparkline"
    WORD_CLOUD = "word_cloud"
    RADAR = "radar"
    POLAR_AREA = "polar_area"
    CANDLESTICK = "candlestick"
    OHLC = "ohlc"
    WATERFALL = "waterfall"
    GANTT = "gantt"
    TIMELINE = "timeline"
    CALENDAR = "calendar"
    CUSTOM = "custom"


class AggregationType(str, Enum):
    """Types of aggregations."""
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
    FIRST = "first"
    LAST = "last"
    CONCAT = "concat"
    LIST = "list"
    CUSTOM = "custom"


class TimeGranularity(str, Enum):
    """Time granularity options."""
    SECOND = "second"
    MINUTE = "minute"
    HOUR = "hour"
    DAY = "day"
    WEEK = "week"
    MONTH = "month"
    QUARTER = "quarter"
    YEAR = "year"
    CUSTOM = "custom"


class ComparisonType(str, Enum):
    """Types of comparisons."""
    PERIOD_OVER_PERIOD = "period_over_period"
    YEAR_OVER_YEAR = "year_over_year"
    SEGMENT_COMPARISON = "segment_comparison"
    COHORT_COMPARISON = "cohort_comparison"
    AB_TEST = "ab_test"
    CUSTOM = "custom"


class ExportFormat(str, Enum):
    """Export formats."""
    PDF = "pdf"
    EXCEL = "excel"
    CSV = "csv"
    IMAGE = "image"
    PNG = "png"
    JPEG = "jpeg"
    SVG = "svg"
    HTML = "html"
    JSON = "json"
    XML = "xml"


class ScheduleFrequency(str, Enum):
    """Schedule frequencies."""
    ONCE = "once"
    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"
    CUSTOM = "custom"


class AlertCondition(str, Enum):
    """Alert conditions."""
    GREATER_THAN = "greater_than"
    LESS_THAN = "less_than"
    EQUAL_TO = "equal_to"
    NOT_EQUAL_TO = "not_equal_to"
    BETWEEN = "between"
    NOT_BETWEEN = "not_between"
    PERCENT_CHANGE = "percent_change"
    ABSOLUTE_CHANGE = "absolute_change"
    ANOMALY = "anomaly"
    CUSTOM = "custom"


class AlertSeverity(str, Enum):
    """Alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class SharingType(str, Enum):
    """Sharing types."""
    PUBLIC = "public"
    PRIVATE = "private"
    RESTRICTED = "restricted"
    EMBED = "embed"
    API = "api"
    EMAIL = "email"


class ThemeType(str, Enum):
    """Theme types."""
    LIGHT = "light"
    DARK = "dark"
    CUSTOM = "custom"


class LayoutType(str, Enum):
    """Layout types."""
    GRID = "grid"
    FLEX = "flex"
    ABSOLUTE = "absolute"
    RESPONSIVE = "responsive"
    CUSTOM = "custom"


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


# Dashboard models


class WidgetConfig(BaseModel):
    """Configuration for a widget."""
    type: ChartType
    title: str
    description: Optional[str] = None
    data_source: str
    query: Optional[str] = None
    dimensions: List[str] = Field(default_factory=list)
    metrics: List[str] = Field(default_factory=list)
    filters: List[Dict[str, Any]] = Field(default_factory=list)
    aggregations: List[Dict[str, Any]] = Field(default_factory=list)
    sort_by: Optional[List[str]] = None
    limit: Optional[int] = None
    time_range: Optional[Dict[str, datetime]] = None
    comparison: Optional[Dict[str, Any]] = None
    styling: Dict[str, Any] = Field(default_factory=dict)
    options: Dict[str, Any] = Field(default_factory=dict)
    refresh_interval: Optional[int] = None
    cache_enabled: bool = True
    cache_ttl: int = Field(default=300, ge=0)


class Widget(BaseModelWithID):
    """Dashboard widget."""
    name: constr(min_length=1, max_length=255)
    config: WidgetConfig
    position: Dict[str, int] = Field(default_factory=dict)
    size: Dict[str, int] = Field(default_factory=dict)
    is_visible: bool = True
    is_collapsed: bool = False
    metadata: Dict[str, Any] = Field(default_factory=dict)


class DashboardConfig(BaseModel):
    """Configuration for a dashboard."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    theme: ThemeType = ThemeType.LIGHT
    layout: LayoutType = LayoutType.GRID
    auto_refresh: bool = False
    refresh_interval: int = Field(default=300, ge=10)
    default_time_range: Optional[str] = None
    timezone: str = "UTC"
    locale: str = "en_US"
    styling: Dict[str, Any] = Field(default_factory=dict)
    permissions: Dict[str, Any] = Field(default_factory=dict)


class Dashboard(BaseModelWithID):
    """Analytics dashboard."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    config: DashboardConfig
    widgets: List[Widget] = Field(default_factory=list)
    is_public: bool = False
    is_favorite: bool = False
    tags: List[str] = Field(default_factory=list)
    owner: Optional[str] = None
    category: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    view_count: int = Field(default=0, ge=0)
    last_viewed: Optional[datetime] = None


# Report models


class ReportConfig(BaseModel):
    """Configuration for a report."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    template: Optional[str] = None
    data_sources: List[str] = Field(default_factory=list)
    queries: List[Dict[str, Any]] = Field(default_factory=list)
    parameters: List[Dict[str, Any]] = Field(default_factory=list)
    styling: Dict[str, Any] = Field(default_factory=dict)
    header: Optional[Dict[str, Any]] = None
    footer: Optional[Dict[str, Any]] = None
    page_size: Optional[str] = "A4"
    orientation: str = "portrait"
    margins: Dict[str, int] = Field(default_factory=lambda: {"top": 20, "bottom": 20, "left": 20, "right": 20})


class Report(BaseModelWithID):
    """Analytics report."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    config: ReportConfig
    schedule: Optional[Dict[str, Any]] = None
    recipients: List[str] = Field(default_factory=list)
    is_public: bool = False
    tags: List[str] = Field(default_factory=list)
    owner: Optional[str] = None
    category: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    last_generated: Optional[datetime] = None
    next_run: Optional[datetime] = None


# Query models


class AnalyticsQuery(BaseModelWithID):
    """Analytics query."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    query_string: str
    query_type: str = "sql"  # sql, nosql, dataframe, etc.
    data_source: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    cache_enabled: bool = True
    cache_ttl: int = Field(default=300, ge=0)
    timeout: int = Field(default=30, ge=1, le=300)
    is_public: bool = False
    tags: List[str] = Field(default_factory=list)
    owner: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    last_executed: Optional[datetime] = None
    execution_count: int = Field(default=0, ge=0)
    avg_execution_time: float = Field(default=0.0, ge=0.0)


class QueryResult(BaseModel):
    """Result of an analytics query."""
    success: bool
    query_id: str
    data: List[Dict[str, Any]] = Field(default_factory=list)
    columns: List[str] = Field(default_factory=list)
    row_count: int = Field(default=0, ge=0)
    execution_time: float = Field(default=0.0, ge=0.0)
    cached: bool = False
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


# Filter models


class Filter(BaseModel):
    """Data filter."""
    field: str
    operator: str  # eq, ne, gt, lt, gte, lte, in, not_in, like, etc.
    value: Any
    logic: str = "and"  # and, or
    enabled: bool = True


class Aggregation(BaseModel):
    """Data aggregation."""
    field: str
    aggregation_type: AggregationType
    alias: Optional[str] = None
    distinct: bool = False
    filter: Optional[str] = None


# Time series models


class TimeSeries(BaseModel):
    """Time series data."""
    timestamp: datetime
    value: float
    metadata: Dict[str, Any] = Field(default_factory=dict)


class TimeSeriesData(BaseModel):
    """Time series data result."""
    data: List[TimeSeries]
    granularity: TimeGranularity
    start_date: datetime
    end_date: datetime
    missing_values: int = Field(default=0, ge=0)


# Comparison models


class Comparison(BaseModel):
    """Data comparison."""
    name: str
    comparison_type: ComparisonType
    baseline: List[Dict[str, Any]]
    comparison: List[Dict[str, Any]]
    metrics: List[str]
    dimensions: List[str] = Field(default_factory=list)


class ComparisonData(BaseModel):
    """Comparison data result."""
    comparison: Comparison
    differences: List[Dict[str, Any]]
    significant_changes: List[Dict[str, Any]]
    confidence: float = Field(default=0.95, ge=0.0, le=1.0)


# Funnel models


class Funnel(BaseModel):
    """Funnel analysis."""
    name: str
    steps: List[Dict[str, Any]]
    total_users: int = Field(default=0, ge=0)
    conversion_rates: List[float] = Field(default_factory=list)
    drop_off_rates: List[float] = Field(default_factory=list)


class FunnelData(BaseModel):
    """Funnel data result."""
    funnel: Funnel
    segment_analysis: Optional[Dict[str, Any]] = None
    time_analysis: Optional[Dict[str, Any]] = None


# Cohort models


class Cohort(BaseModel):
    """Cohort analysis."""
    name: str
    cohort_by: str
    metric: str
    time_periods: List[str]
    data: List[List[float]]


class CohortData(BaseModel):
    """Cohort data result."""
    cohort: Cohort
    retention_rates: List[List[float]]
    average_retention: float


# KPI models


class KPI(BaseModel):
    """Key Performance Indicator."""
    name: str
    value: float
    previous_value: Optional[float] = None
    target: Optional[float] = None
    unit: Optional[str] = None
    format: str = "number"
    trend: Optional[str] = None  # up, down, stable
    change_percent: Optional[float] = None
    change_absolute: Optional[float] = None
    status: str = "neutral"  # good, warning, bad, neutral
    metadata: Dict[str, Any] = Field(default_factory=dict)


class KPIData(BaseModel):
    """KPI data result."""
    kpis: List[KPI]
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# Alert models


class AlertConfig(BaseModel):
    """Alert configuration."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    condition: AlertCondition
    threshold: Any
    metric: str
    dimensions: Optional[List[str]] = None
    severity: AlertSeverity = AlertSeverity.WARNING
    enabled: bool = True
    cooldown: int = Field(default=300, ge=0)
    notification_channels: List[str] = Field(default_factory=list)
    recipients: List[str] = Field(default_factory=list)


class Alert(BaseModelWithID):
    """Alert."""
    name: constr(min_length=1, max_length=255)
    config: AlertConfig
    is_triggered: bool = False
    last_triggered: Optional[datetime] = None
    trigger_count: int = Field(default=0, ge=0)
    owner: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class AlertData(BaseModel):
    """Alert data result."""
    alert: Alert
    current_value: float
    threshold_value: float
    message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# Export models


class ExportConfig(BaseModel):
    """Export configuration."""
    format: ExportFormat
    include_header: bool = True
    include_footer: bool = False
    page_size: Optional[str] = None
    orientation: str = "portrait"
    quality: Optional[str] = None  # for images
    compression: bool = False
    password: Optional[str] = None


class ExportResult(BaseModel):
    """Export result."""
    success: bool
    export_id: str
    format: ExportFormat
    file_path: Optional[str] = None
    download_url: Optional[str] = None
    file_size: int = Field(default=0, ge=0)
    expires_at: Optional[datetime] = None
    message: str


# Schedule models


class ScheduleConfig(BaseModel):
    """Schedule configuration."""
    frequency: ScheduleFrequency
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    cron_expression: Optional[str] = None
    timezone: str = "UTC"
    run_immediately: bool = False


class ScheduleResult(BaseModel):
    """Schedule result."""
    success: bool
    schedule_id: str
    next_run: Optional[datetime] = None
    message: str


# Sharing models


class SharingConfig(BaseModel):
    """Sharing configuration."""
    type: SharingType
    permissions: Dict[str, List[str]] = Field(default_factory=dict)
    expires_at: Optional[datetime] = None
    password: Optional[str] = None
    allow_download: bool = False
    allow_embedding: bool = False


class SharingResult(BaseModel):
    """Sharing result."""
    success: bool
    share_id: str
    share_url: Optional[str] = None
    embed_code: Optional[str] = None
    expires_at: Optional[datetime] = None
    message: str


# API request/response models


class CreateDashboardRequest(BaseModel):
    """Request to create a dashboard."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    config: DashboardConfig
    widgets: List[Widget] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)
    owner: Optional[str] = None
    category: Optional[str] = None


class UpdateDashboardRequest(BaseModel):
    """Request to update a dashboard."""
    name: Optional[constr(min_length=1, max_length=255)] = None
    description: Optional[str] = None
    config: Optional[DashboardConfig] = None
    widgets: Optional[List[Widget]] = None
    tags: Optional[List[str]] = None
    category: Optional[str] = None


class CreateReportRequest(BaseModel):
    """Request to create a report."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    config: ReportConfig
    schedule: Optional[Dict[str, Any]] = None
    recipients: List[str] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)
    owner: Optional[str] = None
    category: Optional[str] = None


class ExecuteQueryRequest(BaseModel):
    """Request to execute a query."""
    query_string: str
    query_type: str = "sql"
    data_source: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    cache_enabled: bool = True
    timeout: int = Field(default=30, ge=1, le=300)


class CreateAlertRequest(BaseModel):
    """Request to create an alert."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    config: AlertConfig
    owner: Optional[str] = None


class ExportRequest(BaseModel):
    """Request to export data."""
    dashboard_id: Optional[str] = None
    report_id: Optional[str] = None
    query_id: Optional[str] = None
    data: Optional[List[Dict[str, Any]]] = None
    config: ExportConfig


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
    "ChartType",
    "AggregationType",
    "TimeGranularity",
    "ComparisonType",
    "ExportFormat",
    "ScheduleFrequency",
    "AlertCondition",
    "AlertSeverity",
    "SharingType",
    "ThemeType",
    "LayoutType",
    # Base models
    "BaseModelWithTimestamp",
    "BaseModelWithID",
    # Dashboard models
    "WidgetConfig",
    "Widget",
    "DashboardConfig",
    "Dashboard",
    # Report models
    "ReportConfig",
    "Report",
    # Query models
    "AnalyticsQuery",
    "QueryResult",
    # Filter models
    "Filter",
    "Aggregation",
    # Time series models
    "TimeSeries",
    "TimeSeriesData",
    # Comparison models
    "Comparison",
    "ComparisonData",
    # Funnel models
    "Funnel",
    "FunnelData",
    # Cohort models
    "Cohort",
    "CohortData",
    # KPI models
    "KPI",
    "KPIData",
    # Alert models
    "AlertConfig",
    "Alert",
    "AlertData",
    # Export models
    "ExportConfig",
    "ExportResult",
    # Schedule models
    "ScheduleConfig",
    "ScheduleResult",
    # Sharing models
    "SharingConfig",
    "SharingResult",
    # API request/response models
    "CreateDashboardRequest",
    "UpdateDashboardRequest",
    "CreateReportRequest",
    "ExecuteQueryRequest",
    "CreateAlertRequest",
    "ExportRequest",
    "ErrorResponse",
    "SuccessResponse",
]
