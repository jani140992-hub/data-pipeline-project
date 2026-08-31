"""
Custom exceptions for the Analytics Dashboard Service.
This module defines all the custom exceptions used throughout the analytics service.
"""

from typing import Optional, Dict, Any, List


class AnalyticsException(Exception):
    """Base exception for analytics errors."""
    
    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        error_code: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.details = details or {}
        self.error_code = error_code
        self.context = context or {}
        super().__init__(self.message)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to dictionary."""
        return {
            "error": self.__class__.__name__,
            "message": self.message,
            "details": self.details,
            "error_code": self.error_code,
            "context": self.context,
        }


class QueryException(AnalyticsException):
    """Exception raised during query execution."""
    pass


class VisualizationException(AnalyticsException):
    """Exception raised during visualization generation."""
    pass


class CalculationException(AnalyticsException):
    """Exception raised during calculations."""
    pass


class ExportException(AnalyticsException):
    """Exception raised during export operations."""
    pass


class SchedulerException(AnalyticsException):
    """Exception raised during scheduling operations."""
    pass


class NotificationException(AnalyticsException):
    """Exception raised during notification operations."""
    pass


class SharingException(AnalyticsException):
    """Exception raised during sharing operations."""
    pass


class ThemeException(AnalyticsException):
    """Exception raised during theme operations."""
    pass


class LayoutException(AnalyticsException):
    """Exception raised during layout operations."""
    pass


class DataSourceException(AnalyticsException):
    """Exception raised during data source operations."""
    pass


class FilterException(AnalyticsException):
    """Exception raised during filtering operations."""
    pass


class AggregationException(AnalyticsException):
    """Exception raised during aggregation operations."""
    pass


class ComparisonException(AnalyticsException):
    """Exception raised during comparison operations."""
    pass


class ForecastException(AnalyticsException):
    """Exception raised during forecasting operations."""
    pass


class AnomalyDetectionException(AnalyticsException):
    """Exception raised during anomaly detection."""
    pass


# Export all exceptions
__all__ = [
    "AnalyticsException",
    "QueryException",
    "VisualizationException",
    "CalculationException",
    "ExportException",
    "SchedulerException",
    "NotificationException",
    "SharingException",
    "ThemeException",
    "LayoutException",
    "DataSourceException",
    "FilterException",
    "AggregationException",
    "ComparisonException",
    "ForecastException",
    "AnomalyDetectionException",
]
