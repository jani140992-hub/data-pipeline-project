"""
Custom exceptions for the Data Processing Engine.
This module defines all the custom exceptions used throughout the processing service.
"""

from typing import Optional, Dict, Any, List


class ProcessingException(Exception):
    """Base exception for processing errors."""
    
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


class TransformationException(ProcessingException):
    """Exception raised during data transformation."""
    pass


class ValidationException(ProcessingException):
    """Exception raised during data validation."""
    
    def __init__(
        self,
        message: str,
        validation_errors: Optional[List[str]] = None,
        validation_details: Optional[Dict[str, Any]] = None,
        **kwargs
    ):
        self.validation_errors = validation_errors or []
        self.validation_details = validation_details or {}
        super().__init__(message, **kwargs)


class EnrichmentException(ProcessingException):
    """Exception raised during data enrichment."""
    pass


class AggregationException(ProcessingException):
    """Exception raised during data aggregation."""
    pass


class FilterException(ProcessingException):
    """Exception raised during data filtering."""
    pass


class SortException(ProcessingException):
    """Exception raised during data sorting."""
    pass


class JoinException(ProcessingException):
    """Exception raised during data join operations."""
    pass


class GroupException(ProcessingException):
    """Exception raised during data grouping."""
    pass


class PivotException(ProcessingException):
    """Exception raised during data pivoting."""
    pass


class WindowException(ProcessingException):
    """Exception raised during window operations."""
    pass


class MLException(ProcessingException):
    """Exception raised during ML operations."""
    
    def __init__(
        self,
        message: str,
        model_type: Optional[str] = None,
        model_id: Optional[str] = None,
        **kwargs
    ):
        self.model_type = model_type
        self.model_id = model_id
        super().__init__(message, **kwargs)


class OptimizationException(ProcessingException):
    """Exception raised during query optimization."""
    pass


class SchedulingException(ProcessingException):
    """Exception raised during job scheduling."""
    pass


class MonitoringException(ProcessingException):
    """Exception raised during monitoring operations."""
    pass


class ResourceException(ProcessingException):
    """Exception raised when resources are insufficient."""
    
    def __init__(
        self,
        message: str,
        resource_type: Optional[str] = None,
        required: Optional[float] = None,
        available: Optional[float] = None,
        **kwargs
    ):
        self.resource_type = resource_type
        self.required = required
        self.available = available
        super().__init__(message, **kwargs)


class TimeoutException(ProcessingException):
    """Exception raised when operation times out."""
    
    def __init__(
        self,
        message: str,
        timeout: Optional[float] = None,
        elapsed: Optional[float] = None,
        **kwargs
    ):
        self.timeout = timeout
        self.elapsed = elapsed
        super().__init__(message, **kwargs)


class MemoryException(ProcessingException):
    """Exception raised when memory is insufficient."""
    
    def __init__(
        self,
        message: str,
        required_memory: Optional[int] = None,
        available_memory: Optional[int] = None,
        **kwargs
    ):
        self.required_memory = required_memory
        self.available_memory = available_memory
        super().__init__(message, **kwargs)


class ConcurrencyException(ProcessingException):
    """Exception raised during concurrent operations."""
    
    def __init__(
        self,
        message: str,
        conflict_type: Optional[str] = None,
        conflicting_job_id: Optional[str] = None,
        **kwargs
    ):
        self.conflict_type = conflict_type
        self.conflicting_job_id = conflicting_job_id
        super().__init__(message, **kwargs)


class DataFormatException(ProcessingException):
    """Exception raised when data format is invalid."""
    
    def __init__(
        self,
        message: str,
        expected_format: Optional[str] = None,
        actual_format: Optional[str] = None,
        **kwargs
    ):
        self.expected_format = expected_format
        self.actual_format = actual_format
        super().__init__(message, **kwargs)


class SchemaException(ProcessingException):
    """Exception raised when schema validation fails."""
    
    def __init__(
        self,
        message: str,
        schema_errors: Optional[List[Dict[str, Any]]] = None,
        **kwargs
    ):
        self.schema_errors = schema_errors or []
        super().__init__(message, **kwargs)


class PipelineException(ProcessingException):
    """Exception raised during pipeline execution."""
    
    def __init__(
        self,
        message: str,
        stage: Optional[str] = None,
        pipeline_id: Optional[str] = None,
        **kwargs
    ):
        self.stage = stage
        self.pipeline_id = pipeline_id
        super().__init__(message, **kwargs)


class CacheException(ProcessingException):
    """Exception raised during cache operations."""
    pass


class StorageException(ProcessingException):
    """Exception raised during storage operations."""
    
    def __init__(
        self,
        message: str,
        storage_type: Optional[str] = None,
        path: Optional[str] = None,
        **kwargs
    ):
        self.storage_type = storage_type
        self.path = path
        super().__init__(message, **kwargs)


class QueueException(ProcessingException):
    """Exception raised during queue operations."""
    pass


class WorkerException(ProcessingException):
    """Exception raised during worker operations."""
    
    def __init__(
        self,
        message: str,
        worker_id: Optional[str] = None,
        worker_type: Optional[str] = None,
        **kwargs
    ):
        self.worker_id = worker_id
        self.worker_type = worker_type
        super().__init__(message, **kwargs)


class OrchestratorException(ProcessingException):
    """Exception raised during orchestration operations."""
    pass


class MetadataException(ProcessingException):
    """Exception raised during metadata operations."""
    pass


class VersioningException(ProcessingException):
    """Exception raised during versioning operations."""
    pass


class TestException(ProcessingException):
    """Exception raised during testing operations."""
    pass


class DocumentationException(ProcessingException):
    """Exception raised during documentation operations."""
    pass


class ConfigurationException(ProcessingException):
    """Exception raised when configuration is invalid."""
    
    def __init__(
        self,
        message: str,
        config_key: Optional[str] = None,
        config_value: Optional[Any] = None,
        **kwargs
    ):
        self.config_key = config_key
        self.config_value = config_value
        super().__init__(message, **kwargs)


class AuthenticationException(ProcessingException):
    """Exception raised when authentication fails."""
    pass


class AuthorizationException(ProcessingException):
    """Exception raised when authorization fails."""
    
    def __init__(
        self,
        message: str,
        required_permission: Optional[str] = None,
        **kwargs
    ):
        self.required_permission = required_permission
        super().__init__(message, **kwargs)


class RateLimitException(ProcessingException):
    """Exception raised when rate limit is exceeded."""
    
    def __init__(
        self,
        message: str,
        limit: Optional[int] = None,
        window: Optional[int] = None,
        **kwargs
    ):
        self.limit = limit
        self.window = window
        super().__init__(message, **kwargs)


class DependencyException(ProcessingException):
    """Exception raised when a dependency is unavailable."""
    
    def __init__(
        self,
        message: str,
        dependency_name: Optional[str] = None,
        dependency_type: Optional[str] = None,
        **kwargs
    ):
        self.dependency_name = dependency_name
        self.dependency_type = dependency_type
        super().__init__(message, **kwargs)


class NetworkException(ProcessingException):
    """Exception raised during network operations."""
    
    def __init__(
        self,
        message: str,
        url: Optional[str] = None,
        status_code: Optional[int] = None,
        **kwargs
    ):
        self.url = url
        self.status_code = status_code
        super().__init__(message, **kwargs)


class SerializationException(ProcessingException):
    """Exception raised during serialization operations."""
    
    def __init__(
        self,
        message: str,
        data_type: Optional[str] = None,
        target_format: Optional[str] = None,
        **kwargs
    ):
        self.data_type = data_type
        self.target_format = target_format
        super().__init__(message, **kwargs)


class DeserializationException(ProcessingException):
    """Exception raised during deserialization operations."""
    
    def __init__(
        self,
        message: str,
        data_type: Optional[str] = None,
        source_format: Optional[str] = None,
        **kwargs
    ):
        self.data_type = data_type
        self.source_format = source_format
        super().__init__(message, **kwargs)


class FileFormatException(ProcessingException):
    """Exception raised when file format is invalid."""
    
    def __init__(
        self,
        message: str,
        file_path: Optional[str] = None,
        expected_format: Optional[str] = None,
        actual_format: Optional[str] = None,
        **kwargs
    ):
        self.file_path = file_path
        self.expected_format = expected_format
        self.actual_format = actual_format
        super().__init__(message, **kwargs)


class DatabaseException(ProcessingException):
    """Exception raised during database operations."""
    
    def __init__(
        self,
        message: str,
        query: Optional[str] = None,
        database: Optional[str] = None,
        table: Optional[str] = None,
        **kwargs
    ):
        self.query = query
        self.database = database
        self.table = table
        super().__init__(message, **kwargs)


class ExternalServiceException(ProcessingException):
    """Exception raised when external service call fails."""
    
    def __init__(
        self,
        message: str,
        service_name: Optional[str] = None,
        endpoint: Optional[str] = None,
        status_code: Optional[int] = None,
        **kwargs
    ):
        self.service_name = service_name
        self.endpoint = endpoint
        self.status_code = status_code
        super().__init__(message, **kwargs)


# Export all exceptions
__all__ = [
    "ProcessingException",
    "TransformationException",
    "ValidationException",
    "EnrichmentException",
    "AggregationException",
    "FilterException",
    "SortException",
    "JoinException",
    "GroupException",
    "PivotException",
    "WindowException",
    "MLException",
    "OptimizationException",
    "SchedulingException",
    "MonitoringException",
    "ResourceException",
    "TimeoutException",
    "MemoryException",
    "ConcurrencyException",
    "DataFormatException",
    "SchemaException",
    "PipelineException",
    "CacheException",
    "StorageException",
    "QueueException",
    "WorkerException",
    "OrchestratorException",
    "MetadataException",
    "VersioningException",
    "TestException",
    "DocumentationException",
    "ConfigurationException",
    "AuthenticationException",
    "AuthorizationException",
    "RateLimitException",
    "DependencyException",
    "NetworkException",
    "SerializationException",
    "DeserializationException",
    "FileFormatException",
    "DatabaseException",
    "ExternalServiceException",
]
