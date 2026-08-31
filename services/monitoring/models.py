"""
Data models for the Monitoring and Logging Service.
This module defines all the data models used throughout the monitoring service.
"""

from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Union, Literal
from enum import Enum
from pydantic import BaseModel, Field, validator, constr
import uuid


class LogLevel(str, Enum):
    """Log levels."""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class MetricType(str, Enum):
    """Metric types."""
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    SUMMARY = "summary"


class AlertSeverity(str, Enum):
    """Alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AlertStatus(str, Enum):
    """Alert status."""
    ACTIVE = "active"
    RESOLVED = "resolved"
    ACKNOWLEDGED = "acknowledged"
    SUPPRESSED = "suppressed"


class HealthStatus(str, Enum):
    """Health status."""
    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"
    DEGRADED = "degraded"
    UNKNOWN = "unknown"


class TraceStatus(str, Enum):
    """Trace status."""
    STARTED = "started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class BaseModelWithTimestamp(BaseModel):
    """Base model with timestamp fields."""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class BaseModelWithID(BaseModelWithTimestamp):
    """Base model with ID field."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))


class LogEntry(BaseModelWithID):
    """Log entry model."""
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    level: LogLevel
    message: str
    service: Optional[str] = None
    component: Optional[str] = None
    host: Optional[str] = None
    user_id: Optional[str] = None
    request_id: Optional[str] = None
    trace_id: Optional[str] = None
    span_id: Optional[str] = None
    tags: Dict[str, str] = Field(default_factory=dict)
    extra: Dict[str, Any] = Field(default_factory=dict)


class LogFilter(BaseModel):
    """Log filter model."""
    level: Optional[LogLevel] = None
    service: Optional[str] = None
    component: Optional[str] = None
    host: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    tags: Optional[Dict[str, str]] = None
    message_pattern: Optional[str] = None


class LogQuery(BaseModel):
    """Log query model."""
    filters: LogFilter = Field(default_factory=LogFilter)
    limit: int = Field(default=100, ge=1, le=10000)
    offset: int = Field(default=0, ge=0)
    sort_by: Optional[str] = "timestamp"
    sort_order: str = "desc"


class Metric(BaseModelWithID):
    """Metric model."""
    name: str
    type: MetricType
    value: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    labels: Dict[str, str] = Field(default_factory=dict)
    help: Optional[str] = None


class MetricQuery(BaseModel):
    """Metric query model."""
    name: str
    labels: Optional[Dict[str, str]] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    aggregation: Optional[str] = None
    step: Optional[str] = None


class AlertRule(BaseModelWithID):
    """Alert rule model."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    condition: str
    severity: AlertSeverity = AlertSeverity.WARNING
    enabled: bool = True
    labels: Dict[str, str] = Field(default_factory=dict)
    annotations: Dict[str, str] = Field(default_factory=dict)
    notification_channels: List[str] = Field(default_factory=list)


class Alert(BaseModelWithID):
    """Alert model."""
    rule_id: str
    rule_name: str
    severity: AlertSeverity
    status: AlertStatus = AlertStatus.ACTIVE
    message: str
    value: float
    threshold: float
    labels: Dict[str, str] = Field(default_factory=dict)
    annotations: Dict[str, str] = Field(default_factory=dict)
    triggered_at: datetime = Field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None
    acknowledged_at: Optional[datetime] = None
    acknowledged_by: Optional[str] = None


class Trace(BaseModelWithID):
    """Trace model."""
    trace_id: str
    span_id: str
    parent_span_id: Optional[str] = None
    operation_name: str
    service: Optional[str] = None
    status: TraceStatus = TraceStatus.STARTED
    start_time: datetime = Field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    duration: Optional[float] = None
    tags: Dict[str, str] = Field(default_factory=dict)
    logs: List[Dict[str, Any]] = Field(default_factory=list)


class HealthCheck(BaseModelWithID):
    """Health check model."""
    name: constr(min_length=1, max_length=255)
    description: Optional[str] = None
    check_type: str
    target: str
    interval: int = Field(default=60, ge=10, le=3600)
    timeout: int = Field(default=30, ge=1, le=300)
    enabled: bool = True


class HealthCheckResult(BaseModel):
    """Health check result model."""
    check_id: str
    check_name: str
    status: HealthStatus
    message: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    response_time: float = Field(default=0.0, ge=0.0)
    details: Dict[str, Any] = Field(default_factory=dict)


__all__ = [
    "LogLevel",
    "MetricType",
    "AlertSeverity",
    "AlertStatus",
    "HealthStatus",
    "TraceStatus",
    "BaseModelWithTimestamp",
    "BaseModelWithID",
    "LogEntry",
    "LogFilter",
    "LogQuery",
    "Metric",
    "MetricQuery",
    "AlertRule",
    "Alert",
    "Trace",
    "HealthCheck",
    "HealthCheckResult",
]
