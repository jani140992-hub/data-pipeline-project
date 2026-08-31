"""
Core utility functions for the data pipeline project.
This module provides common utility functions used across all services.
"""

import os
import sys
import time
import uuid
import hashlib
import secrets
import string
import re
import json
import math
import functools
import asyncio
import threading
import inspect
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Optional, Union, List, Dict, Tuple, TypeVar, Generator
from contextlib import contextmanager
from functools import wraps
from decimal import Decimal, getcontext
from enum import Enum

# Type variables for generic functions
T = TypeVar('T')
F = TypeVar('F', bound=Callable[..., Any])


class StatusCode(Enum):
    """HTTP status codes."""
    OK = 200
    CREATED = 201
    ACCEPTED = 202
    NO_CONTENT = 204
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    NOT_FOUND = 404
    METHOD_NOT_ALLOWED = 405
    CONFLICT = 409
    UNPROCESSABLE_ENTITY = 422
    TOO_MANY_REQUESTS = 429
    INTERNAL_SERVER_ERROR = 500
    NOT_IMPLEMENTED = 501
    BAD_GATEWAY = 502
    SERVICE_UNAVAILABLE = 503
    GATEWAY_TIMEOUT = 504


class ErrorMessages:
    """Standard error messages."""
    VALIDATION_ERROR = "Validation failed"
    AUTHENTICATION_ERROR = "Authentication failed"
    AUTHORIZATION_ERROR = "Authorization failed"
    NOT_FOUND_ERROR = "Resource not found"
    CONFLICT_ERROR = "Resource conflict"
    RATE_LIMIT_ERROR = "Rate limit exceeded"
    TIMEOUT_ERROR = "Request timeout"
    INTERNAL_ERROR = "Internal server error"
    DATABASE_ERROR = "Database error"
    NETWORK_ERROR = "Network error"
    FILE_ERROR = "File operation error"
    CONFIGURATION_ERROR = "Configuration error"
    PARSE_ERROR = "Parse error"
    ENCRYPTION_ERROR = "Encryption error"
    DECRYPTION_ERROR = "Decryption error"


class SuccessMessages:
    """Standard success messages."""
    CREATED = "Resource created successfully"
    UPDATED = "Resource updated successfully"
    DELETED = "Resource deleted successfully"
    PROCESSED = "Data processed successfully"
    UPLOADED = "File uploaded successfully"
    DOWNLOADED = "File downloaded successfully"
    IMPORTED = "Data imported successfully"
    EXPORTED = "Data exported successfully"
    SYNCED = "Data synchronized successfully"
    BACKED_UP = "Backup completed successfully"
    RESTORED = "Restore completed successfully"


class DataFormats(Enum):
    """Supported data formats."""
    JSON = "json"
    CSV = "csv"
    XML = "xml"
    PARQUET = "parquet"
    EXCEL = "excel"
    YAML = "yaml"
    AVRO = "avro"
    ORC = "orc"
    PROTOBUF = "protobuf"
    MSGPACK = "msgpack"


class FileExtensions(Enum):
    """Supported file extensions."""
    JSON = ".json"
    CSV = ".csv"
    XML = ".xml"
    PARQUET = ".parquet"
    EXCEL_XLSX = ".xlsx"
    EXCEL_XLS = ".xls"
    YAML = ".yaml"
    YAML_YML = ".yml"
    AVRO = ".avro"
    ORC = ".orc"
    PROTOBUF = ".pb"
    MSGPACK = ".msgpack"
    TXT = ".txt"
    LOG = ".log"
    PDF = ".pdf"
    ZIP = ".zip"
    TAR = ".tar"
    GZ = ".gz"


class SupportedLanguages(Enum):
    """Supported programming languages."""
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    JAVA = "java"
    CSHARP = "csharp"
    CPP = "cpp"
    GO = "go"
    RUST = "rust"
    RUBY = "ruby"
    PHP = "php"
    SWIFT = "swift"
    KOTLIN = "kotlin"
    SCALA = "scala"
    R = "r"
    MATLAB = "matlab"
    SQL = "sql"


class TimeZones(Enum):
    """Common time zones."""
    UTC = "UTC"
    AMERICA_NEW_YORK = "America/New_York"
    AMERICA_LOS_ANGELES = "America/Los_Angeles"
    AMERICA_CHICAGO = "America/Chicago"
    EUROPE_LONDON = "Europe/London"
    EUROPE_PARIS = "Europe/Paris"
    EUROPE_BERLIN = "Europe/Berlin"
    ASIA_TOKYO = "Asia/Tokyo"
    ASIA_SHANGHAI = "Asia/Shanghai"
    ASIA_DUBAI = "Asia/Dubai"
    AUSTRALIA_SYDNEY = "Australia/Sydney"


class Currencies(Enum):
    """Supported currencies."""
    USD = "USD"
    EUR = "EUR"
    GBP = "GBP"
    JPY = "JPY"
    CNY = "CNY"
    INR = "INR"
    AUD = "AUD"
    CAD = "CAD"
    CHF = "CHF"
    SEK = "SEK"
    NOK = "NOK"
    DKK = "DKK"
    SGD = "SGD"
    HKD = "HKD"
    KRW = "KRW"


class Categories(Enum):
    """E-commerce product categories."""
    ELECTRONICS = "electronics"
    CLOTHING = "clothing"
    FOOD = "food"
    BEVERAGES = "beverages"
    HOME = "home"
    GARDEN = "garden"
    TOYS = "toys"
    SPORTS = "sports"
    AUTOMOTIVE = "automotive"
    BOOKS = "books"
    HEALTH = "health"
    BEAUTY = "beauty"
    JEWELRY = "jewelry"
    MUSIC = "music"
    ART = "art"


# Logging utility
def logger(level: str = "INFO", message: str = "", extra: Optional[Dict[str, Any]] = None) -> None:
    """
    Log a message with the specified level.
    
    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        message: Log message
        extra: Additional context information
    """
    import logging
    from logging import Formatter, StreamHandler
    
    # Configure logging if not already configured
    if not logging.getLogger().handlers:
        logging.basicConfig(
            level=getattr(logging, level.upper()),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[StreamHandler(sys.stdout)]
        )
    
    log = logging.getLogger(__name__)
    log_func = getattr(log, level.lower(), log.info)
    
    if extra:
        log_func(f"{message} - Extra: {json.dumps(extra)}")
    else:
        log_func(message)


def get_timestamp(format: str = "%Y-%m-%d %H:%M:%S", timezone_str: str = "UTC") -> str:
    """
    Get current timestamp in specified format.
    
    Args:
        format: Timestamp format string
        timezone_str: Timezone string
        
    Returns:
        Formatted timestamp string
    """
    from datetime import datetime
    import pytz
    
    tz = pytz.timezone(timezone_str)
    return datetime.now(tz).strftime(format)


def generate_id(prefix: str = "", length: int = 32) -> str:
    """
    Generate a unique identifier.
    
    Args:
        prefix: Optional prefix for the ID
        length: Length of the random part
        
    Returns:
        Unique identifier string
    """
    random_part = secrets.token_hex(length // 2)
    if prefix:
        return f"{prefix}_{random_part}"
    return random_part


def generate_uuid() -> str:
    """
    Generate a UUID4 string.
    
    Returns:
        UUID4 string
    """
    return str(uuid.uuid4())


def validate_email(email: str) -> bool:
    """
    Validate email address format.
    
    Args:
        email: Email address to validate
        
    Returns:
        True if valid, False otherwise
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_phone(phone: str) -> bool:
    """
    Validate phone number format.
    
    Args:
        phone: Phone number to validate
        
    Returns:
        True if valid, False otherwise
    """
    # Remove common separators
    cleaned = re.sub(r'[\s\-\(\)\.]', '', phone)
    # Check if it's a valid phone number (10-15 digits)
    pattern = r'^\+?[1-9]\d{9,14}$'
    return re.match(pattern, cleaned) is not None


def sanitize_string(input_string: str, allowed_chars: Optional[str] = None) -> str:
    """
    Sanitize a string by removing potentially dangerous characters.
    
    Args:
        input_string: String to sanitize
        allowed_chars: Additional allowed characters
        
    Returns:
        Sanitized string
    """
    if allowed_chars is None:
        allowed_chars = string.ascii_letters + string.digits + ' _-'
    
    sanitized = ''.join(char for char in input_string if char in allowed_chars)
    return sanitized.strip()


def format_bytes(bytes_value: int, precision: int = 2) -> str:
    """
    Format bytes into human-readable format.
    
    Args:
        bytes_value: Number of bytes
        precision: Decimal precision
        
    Returns:
        Formatted string (e.g., "1.5 MB")
    """
    if bytes_value == 0:
        return "0 Bytes"
    
    units = ["Bytes", "KB", "MB", "GB", "TB", "PB", "EB", "ZB", "YB"]
    k = 1024
    i = 0
    
    while bytes_value >= k and i < len(units) - 1:
        bytes_value /= k
        i += 1
    
    return f"{round(bytes_value, precision)} {units[i]}"


def format_duration(seconds: float, precision: int = 2) -> str:
    """
    Format duration in seconds to human-readable format.
    
    Args:
        seconds: Duration in seconds
        precision: Decimal precision
        
    Returns:
        Formatted string (e.g., "1h 30m 45s")
    """
    if seconds < 1:
        return f"{round(seconds * 1000, precision)}ms"
    
    intervals = [
        ('days', 86400),
        ('hours', 3600),
        ('minutes', 60),
        ('seconds', 1),
    ]
    
    result = []
    for name, count in intervals:
        value = seconds // count
        if value:
            seconds -= value * count
            if value == 1:
                name = name.rstrip('s')
            result.append(f"{int(value)}{name[0]}")
    
    return ' '.join(result) if result else '0s'


def retry(
    max_attempts: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: Tuple[Exception, ...] = (Exception,),
    on_retry: Optional[Callable[[Exception, int], None]] = None
) -> Callable:
    """
    Decorator to retry a function on failure.
    
    Args:
        max_attempts: Maximum number of retry attempts
        delay: Initial delay between retries in seconds
        backoff: Multiplier for delay after each retry
        exceptions: Tuple of exceptions to catch
        on_retry: Callback function called on each retry
        
    Returns:
        Decorated function
    """
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            current_delay = delay
            last_exception = None
            
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        if on_retry:
                            on_retry(e, attempt + 1)
                        time.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        raise
            
            raise last_exception  # type: ignore
        
        return wrapper  # type: ignore
    
    return decorator


def async_retry(
    max_attempts: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: Tuple[Exception, ...] = (Exception,),
    on_retry: Optional[Callable[[Exception, int], Any]] = None
) -> Callable:
    """
    Decorator to retry an async function on failure.
    
    Args:
        max_attempts: Maximum number of retry attempts
        delay: Initial delay between retries in seconds
        backoff: Multiplier for delay after each retry
        exceptions: Tuple of exceptions to catch
        on_retry: Callback function called on each retry
        
    Returns:
        Decorated async function
    """
    def decorator(func: F) -> F:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            current_delay = delay
            last_exception = None
            
            for attempt in range(max_attempts):
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        if on_retry:
                            await on_retry(e, attempt + 1)
                        await asyncio.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        raise
            
            raise last_exception  # type: ignore
        
        return wrapper  # type: ignore
    
    return decorator


def rate_limit(calls: int, period: float = 1.0) -> Callable:
    """
    Decorator to rate limit function calls.
    
    Args:
        calls: Maximum number of calls allowed
        period: Time period in seconds
        
    Returns:
        Decorated function
    """
    def decorator(func: F) -> F:
        timestamps = []
        lock = threading.Lock()
        
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            with lock:
                now = time.time()
                # Remove timestamps older than the period
                timestamps[:] = [t for t in timestamps if now - t < period]
                
                if len(timestamps) >= calls:
                    # Wait until the oldest timestamp is outside the period
                    sleep_time = timestamps[0] + period - now
                    if sleep_time > 0:
                        time.sleep(sleep_time)
                        # Clean up old timestamps after sleeping
                        now = time.time()
                        timestamps[:] = [t for t in timestamps if now - t < period]
                
                timestamps.append(now)
            
            return func(*args, **kwargs)
        
        return wrapper  # type: ignore
    
    return decorator


def cache(ttl: int = 300, maxsize: int = 128) -> Callable:
    """
    Decorator to cache function results.
    
    Args:
        ttl: Time to live in seconds
        maxsize: Maximum cache size
        
    Returns:
        Decorated function
    """
    def decorator(func: F) -> F:
        cache_dict = {}
        lock = threading.Lock()
        
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            # Create a cache key from arguments
            key = (args, frozenset(kwargs.items()))
            
            with lock:
                # Check if result is in cache and not expired
                if key in cache_dict:
                    result, timestamp = cache_dict[key]
                    if time.time() - timestamp < ttl:
                        return result
                    else:
                        # Remove expired entry
                        del cache_dict[key]
                
                # Check cache size limit
                if len(cache_dict) >= maxsize:
                    # Remove oldest entry
                    oldest_key = min(cache_dict.keys(), key=lambda k: cache_dict[k][1])
                    del cache_dict[oldest_key]
                
                # Call function and cache result
                result = func(*args, **kwargs)
                cache_dict[key] = (result, time.time())
                
                return result
        
        return wrapper  # type: ignore
    
    return decorator


def measure_time(func: F) -> F:
    """
    Decorator to measure function execution time.
    
    Args:
        func: Function to measure
        
    Returns:
        Decorated function
    """
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        execution_time = end_time - start_time
        
        logger(
            level="INFO",
            message=f"Function {func.__name__} executed in {format_duration(execution_time)}",
            extra={"function": func.__name__, "execution_time": execution_time}
        )
        
        return result
    
    return wrapper  # type: ignore


def handle_exceptions(
    default_return: Any = None,
    log_exception: bool = True,
    reraise: bool = False
) -> Callable:
    """
    Decorator to handle exceptions in functions.
    
    Args:
        default_return: Value to return on exception
        log_exception: Whether to log the exception
        reraise: Whether to re-raise the exception
        
    Returns:
        Decorated function
    """
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if log_exception:
                    logger(
                        level="ERROR",
                        message=f"Exception in {func.__name__}: {str(e)}",
                        extra={"function": func.__name__, "exception": str(e), "type": type(e).__name__}
                    )
                
                if reraise:
                    raise
                
                return default_return
        
        return wrapper  # type: ignore
    
    return decorator


class classproperty:
    """
    Descriptor for class-level properties.
    Allows defining properties at the class level.
    """
    
    def __init__(self, fget: Callable):
        self.fget = fget
    
    def __get__(self, owner_self: Any, owner_cls: Optional[type] = None) -> Any:
        if owner_cls is None:
            owner_cls = type(owner_self)
        return self.fget(owner_cls)


def singleton(cls: type) -> type:
    """
    Decorator to make a class a singleton.
    
    Args:
        cls: Class to make singleton
        
    Returns:
        Singleton class
    """
    instances = {}
    lock = threading.Lock()
    
    @wraps(cls)
    def get_instance(*args, **kwargs) -> Any:
        if cls not in instances:
            with lock:
                if cls not in instances:
                    instances[cls] = cls(*args, **kwargs)
        return instances[cls]
    
    return get_instance  # type: ignore


def truncate_string(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate a string to a maximum length.
    
    Args:
        text: String to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated
        
    Returns:
        Truncated string
    """
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def clean_string(text: str) -> str:
    """
    Clean a string by removing extra whitespace and special characters.
    
    Args:
        text: String to clean
        
    Returns:
        Cleaned string
    """
    # Remove extra whitespace
    text = ' '.join(text.split())
    # Remove special characters except basic punctuation
    text = re.sub(r'[^\w\s.,!?-]', '', text)
    return text.strip()


def normalize_string(text: str) -> str:
    """
    Normalize a string by converting to lowercase and removing accents.
    
    Args:
        text: String to normalize
        
    Returns:
        Normalized string
    """
    import unicodedata
    
    # Convert to lowercase
    text = text.lower()
    # Remove accents
    text = unicodedata.normalize('NFKD', text)
    text = ''.join(c for c in text if not unicodedata.combining(c))
    
    return text


def slugify(text: str) -> str:
    """
    Convert a string to a URL-friendly slug.
    
    Args:
        text: String to slugify
        
    Returns:
        Slug string
    """
    text = normalize_string(text)
    text = re.sub(r'[^a-z0-9\s-]', '', text)
    text = re.sub(r'[\s-]+', '-', text)
    return text.strip('-')


def camel_case(text: str) -> str:
    """
    Convert a string to camelCase.
    
    Args:
        text: String to convert
        
    Returns:
        camelCase string
    """
    words = text.split('_')
    return words[0].lower() + ''.join(word.capitalize() for word in words[1:])


def snake_case(text: str) -> str:
    """
    Convert a string to snake_case.
    
    Args:
        text: String to convert
        
    Returns:
        snake_case string
    """
    text = re.sub(r'(?<!^)(?=[A-Z])', '_', text).lower()
    return text


def kebab_case(text: str) -> str:
    """
    Convert a string to kebab-case.
    
    Args:
        text: String to convert
        
    Returns:
        kebab-case string
    """
    text = snake_case(text)
    return text.replace('_', '-')


def pascal_case(text: str) -> str:
    """
    Convert a string to PascalCase.
    
    Args:
        text: String to convert
        
    Returns:
        PascalCase string
    """
    words = text.split('_')
    return ''.join(word.capitalize() for word in words)


def generate_random_string(length: int = 32, include_uppercase: bool = True, 
                         include_lowercase: bool = True, include_digits: bool = True,
                         include_special: bool = False) -> str:
    """
    Generate a random string with specified character sets.
    
    Args:
        length: Length of the string
        include_uppercase: Include uppercase letters
        include_lowercase: Include lowercase letters
        include_digits: Include digits
        include_special: Include special characters
        
    Returns:
        Random string
    """
    chars = ''
    if include_uppercase:
        chars += string.ascii_uppercase
    if include_lowercase:
        chars += string.ascii_lowercase
    if include_digits:
        chars += string.digits
    if include_special:
        chars += string.punctuation
    
    if not chars:
        chars = string.ascii_letters
    
    return ''.join(secrets.choice(chars) for _ in range(length))


def levenshtein_distance(s1: str, s2: str) -> int:
    """
    Calculate the Levenshtein distance between two strings.
    
    Args:
        s1: First string
        s2: Second string
        
    Returns:
        Levenshtein distance
    """
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    
    if len(s2) == 0:
        return len(s1)
    
    previous_row = range(len(s2) + 1)
    
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        
        previous_row = current_row
    
    return previous_row[-1]


def similarity_score(s1: str, s2: str) -> float:
    """
    Calculate similarity score between two strings (0.0 to 1.0).
    
    Args:
        s1: First string
        s2: Second string
        
    Returns:
        Similarity score
    """
    if not s1 and not s2:
        return 1.0
    
    if not s1 or not s2:
        return 0.0
    
    distance = levenshtein_distance(s1, s2)
    max_length = max(len(s1), len(s2))
    
    return 1.0 - (distance / max_length)


def extract_emails(text: str) -> List[str]:
    """
    Extract email addresses from text.
    
    Args:
        text: Text to extract emails from
        
    Returns:
        List of email addresses
    """
    pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    return re.findall(pattern, text)


def extract_urls(text: str) -> List[str]:
    """
    Extract URLs from text.
    
    Args:
        text: Text to extract URLs from
        
    Returns:
        List of URLs
    """
    pattern = r'https?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+[/\w .-]*/?'
    return re.findall(pattern, text)


def extract_phone_numbers(text: str) -> List[str]:
    """
    Extract phone numbers from text.
    
    Args:
        text: Text to extract phone numbers from
        
    Returns:
        List of phone numbers
    """
    pattern = r'\+?[\d\s\-\(\)\.]{10,}'
    return re.findall(pattern, text)


def extract_dates(text: str) -> List[str]:
    """
    Extract dates from text.
    
    Args:
        text: Text to extract dates from
        
    Returns:
        List of date strings
    """
    patterns = [
        r'\d{4}-\d{2}-\d{2}',  # YYYY-MM-DD
        r'\d{2}/\d{2}/\d{4}',  # MM/DD/YYYY
        r'\d{2}-\d{2}-\d{4}',  # DD-MM-YYYY
        r'\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}',  # DD Month YYYY
    ]
    
    dates = []
    for pattern in patterns:
        dates.extend(re.findall(pattern, text, re.IGNORECASE))
    
    return dates


def extract_numbers(text: str) -> List[float]:
    """
    Extract numbers from text.
    
    Args:
        text: Text to extract numbers from
        
    Returns:
        List of numbers
    """
    pattern = r'-?\d+\.?\d*'
    matches = re.findall(pattern, text)
    return [float(match) for match in matches]


def extract_currency(text: str) -> List[str]:
    """
    Extract currency amounts from text.
    
    Args:
        text: Text to extract currency from
        
    Returns:
        List of currency strings
    """
    pattern = r'[$€£¥₹]\s*-?\d+\.?\d*|\d+\.?\d*\s*[$€£¥₹]'
    return re.findall(pattern, text)


def calculate_percentage(part: float, total: float, precision: int = 2) -> float:
    """
    Calculate percentage.
    
    Args:
        part: Part value
        total: Total value
        precision: Decimal precision
        
    Returns:
        Percentage value
    """
    if total == 0:
        return 0.0
    
    return round((part / total) * 100, precision)


def calculate_average(numbers: List[float]) -> float:
    """
    Calculate average of numbers.
    
    Args:
        numbers: List of numbers
        
    Returns:
        Average value
    """
    if not numbers:
        return 0.0
    
    return sum(numbers) / len(numbers)


def calculate_median(numbers: List[float]) -> float:
    """
    Calculate median of numbers.
    
    Args:
        numbers: List of numbers
        
    Returns:
        Median value
    """
    if not numbers:
        return 0.0
    
    sorted_numbers = sorted(numbers)
    n = len(sorted_numbers)
    
    if n % 2 == 0:
        return (sorted_numbers[n // 2 - 1] + sorted_numbers[n // 2]) / 2
    else:
        return sorted_numbers[n // 2]


def calculate_mode(numbers: List[float]) -> List[float]:
    """
    Calculate mode(s) of numbers.
    
    Args:
        numbers: List of numbers
        
    Returns:
        List of mode values
    """
    if not numbers:
        return []
    
    from collections import Counter
    counter = Counter(numbers)
    max_count = max(counter.values())
    
    return [num for num, count in counter.items() if count == max_count]


def calculate_std_dev(numbers: List[float]) -> float:
    """
    Calculate standard deviation of numbers.
    
    Args:
        numbers: List of numbers
        
    Returns:
        Standard deviation
    """
    if not numbers:
        return 0.0
    
    avg = calculate_average(numbers)
    variance = sum((x - avg) ** 2 for x in numbers) / len(numbers)
    
    return math.sqrt(variance)


def calculate_variance(numbers: List[float]) -> float:
    """
    Calculate variance of numbers.
    
    Args:
        numbers: List of numbers
        
    Returns:
        Variance
    """
    if not numbers:
        return 0.0
    
    avg = calculate_average(numbers)
    return sum((x - avg) ** 2 for x in numbers) / len(numbers)


def round_number(number: float, precision: int = 2) -> float:
    """
    Round a number to specified precision.
    
    Args:
        number: Number to round
        precision: Decimal precision
        
    Returns:
        Rounded number
    """
    return round(number, precision)


def format_number(number: float, precision: int = 2, thousands_separator: bool = True) -> str:
    """
    Format a number for display.
    
    Args:
        number: Number to format
        precision: Decimal precision
        thousands_separator: Whether to use thousands separator
        
    Returns:
        Formatted number string
    """
    rounded = round_number(number, precision)
    
    if thousands_separator:
        return f"{rounded:,.{precision}f}"
    else:
        return f"{rounded:.{precision}f}"


def format_currency(amount: float, currency: str = "USD", precision: int = 2) -> str:
    """
    Format an amount as currency.
    
    Args:
        amount: Amount to format
        currency: Currency code
        precision: Decimal precision
        
    Returns:
        Formatted currency string
    """
    currency_symbols = {
        "USD": "$",
        "EUR": "€",
        "GBP": "£",
        "JPY": "¥",
        "CNY": "¥",
        "INR": "₹",
        "AUD": "A$",
        "CAD": "C$",
        "CHF": "Fr",
        "SEK": "kr",
        "NOK": "kr",
        "DKK": "kr",
        "SGD": "S$",
        "HKD": "HK$",
        "KRW": "₩",
    }
    
    symbol = currency_symbols.get(currency, currency)
    formatted = format_number(amount, precision)
    
    return f"{symbol}{formatted}"


def format_percent(value: float, precision: int = 2) -> str:
    """
    Format a value as percentage.
    
    Args:
        value: Value to format (0.0 to 1.0)
        precision: Decimal precision
        
    Returns:
        Formatted percentage string
    """
    return f"{value * 100:.{precision}f}%"


def clamp(value: float, min_value: float, max_value: float) -> float:
    """
    Clamp a value between min and max.
    
    Args:
        value: Value to clamp
        min_value: Minimum value
        max_value: Maximum value
        
    Returns:
        Clamped value
    """
    return max(min_value, min(max_value, value))


def normalize(value: float, min_value: float, max_value: float) -> float:
    """
    Normalize a value to 0-1 range.
    
    Args:
        value: Value to normalize
        min_value: Minimum value in range
        max_value: Maximum value in range
        
    Returns:
        Normalized value
    """
    if max_value == min_value:
        return 0.0
    
    return (value - min_value) / (max_value - min_value)


def denormalize(value: float, min_value: float, max_value: float) -> float:
    """
    Denormalize a value from 0-1 range.
    
    Args:
        value: Normalized value (0-1)
        min_value: Minimum value in range
        max_value: Maximum value in range
        
    Returns:
        Denormalized value
    """
    return value * (max_value - min_value) + min_value


def interpolate(x1: float, y1: float, x2: float, y2: float, x: float) -> float:
    """
    Linear interpolation between two points.
    
    Args:
        x1: X coordinate of first point
        y1: Y coordinate of first point
        x2: X coordinate of second point
        y2: Y coordinate of second point
        x: X coordinate to interpolate
        
    Returns:
        Interpolated Y value
    """
    if x2 == x1:
        return y1
    
    return y1 + (y2 - y1) * (x - x1) / (x2 - x1)


def extrapolate(x1: float, y1: float, x2: float, y2: float, x: float) -> float:
    """
    Linear extrapolation from two points.
    
    Args:
        x1: X coordinate of first point
        y1: Y coordinate of first point
        x2: X coordinate of second point
        y2: Y coordinate of second point
        x: X coordinate to extrapolate
        
    Returns:
        Extrapolated Y value
    """
    return interpolate(x1, y1, x2, y2, x)


@contextmanager
def context_timer() -> Generator[None, None, None]:
    """
    Context manager to measure execution time.
    
    Yields:
        None
    """
    start_time = time.time()
    try:
        yield
    finally:
        end_time = time.time()
        execution_time = end_time - start_time
        logger(
            level="INFO",
            message=f"Context executed in {format_duration(execution_time)}",
            extra={"execution_time": execution_time}
        )


def chunk_list(items: List[Any], chunk_size: int) -> Generator[List[Any], None, None]:
    """
    Split a list into chunks.
    
    Args:
        items: List to chunk
        chunk_size: Size of each chunk
        
    Yields:
        Chunk of items
    """
    for i in range(0, len(items), chunk_size):
        yield items[i:i + chunk_size]


def flatten_list(nested_list: List[Any]) -> List[Any]:
    """
    Flatten a nested list.
    
    Args:
        nested_list: Nested list to flatten
        
    Returns:
        Flattened list
    """
    result = []
    
    for item in nested_list:
        if isinstance(item, list):
            result.extend(flatten_list(item))
        else:
            result.append(item)
    
    return result


def merge_dicts(*dicts: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge multiple dictionaries.
    
    Args:
        *dicts: Dictionaries to merge
        
    Returns:
        Merged dictionary
    """
    result = {}
    
    for d in dicts:
        result.update(d)
    
    return result


def deep_merge_dicts(dict1: Dict[str, Any], dict2: Dict[str, Any]) -> Dict[str, Any]:
    """
    Deep merge two dictionaries.
    
    Args:
        dict1: First dictionary
        dict2: Second dictionary
        
    Returns:
        Deep merged dictionary
    """
    result = dict1.copy()
    
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge_dicts(result[key], value)
        else:
            result[key] = value
    
    return result


def get_nested_value(data: Dict[str, Any], path: str, default: Any = None) -> Any:
    """
    Get a nested value from a dictionary using dot notation.
    
    Args:
        data: Dictionary to get value from
        path: Dot-separated path (e.g., "user.address.city")
        default: Default value if path not found
        
    Returns:
        Value at path or default
    """
    keys = path.split('.')
    current = data
    
    for key in keys:
        if isinstance(current, dict) and key in current:
            current = current[key]
        else:
            return default
    
    return current


def set_nested_value(data: Dict[str, Any], path: str, value: Any) -> Dict[str, Any]:
    """
    Set a nested value in a dictionary using dot notation.
    
    Args:
        data: Dictionary to set value in
        path: Dot-separated path (e.g., "user.address.city")
        value: Value to set
        
    Returns:
        Modified dictionary
    """
    keys = path.split('.')
    current = data
    
    for key in keys[:-1]:
        if key not in current:
            current[key] = {}
        current = current[key]
    
    current[keys[-1]] = value
    return data


def remove_none_values(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Remove None values from a dictionary.
    
    Args:
        data: Dictionary to clean
        
    Returns:
        Dictionary without None values
    """
    return {k: v for k, v in data.items() if v is not None}


def convert_to_bool(value: Any) -> bool:
    """
    Convert a value to boolean.
    
    Args:
        value: Value to convert
        
    Returns:
        Boolean value
    """
    if isinstance(value, bool):
        return value
    
    if isinstance(value, str):
        return value.lower() in ('true', 'yes', '1', 'on')
    
    if isinstance(value, (int, float)):
        return value != 0
    
    return bool(value)


def hash_string(text: str, algorithm: str = "sha256") -> str:
    """
    Hash a string using specified algorithm.
    
    Args:
        text: String to hash
        algorithm: Hash algorithm (md5, sha1, sha256, sha512)
        
    Returns:
        Hashed string
    """
    hash_func = getattr(hashlib, algorithm, hashlib.sha256)
    return hash_func(text.encode()).hexdigest()


def encode_base64(text: str) -> str:
    """
    Encode a string to base64.
    
    Args:
        text: String to encode
        
    Returns:
        Base64 encoded string
    """
    import base64
    return base64.b64encode(text.encode()).decode()


def decode_base64(text: str) -> str:
    """
    Decode a base64 string.
    
    Args:
        text: Base64 encoded string
        
    Returns:
        Decoded string
    """
    import base64
    return base64.b64decode(text.encode()).decode()


def get_system_info() -> Dict[str, Any]:
    """
    Get system information.
    
    Returns:
        Dictionary with system information
    """
    import platform
    import psutil
    
    return {
        "platform": platform.platform(),
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "python_version": platform.python_version(),
        "cpu_count": psutil.cpu_count(),
        "memory_total": format_bytes(psutil.virtual_memory().total),
        "memory_available": format_bytes(psutil.virtual_memory().available),
        "disk_total": format_bytes(psutil.disk_usage('/').total),
        "disk_used": format_bytes(psutil.disk_usage('/').used),
        "disk_free": format_bytes(psutil.disk_usage('/').free),
    }


def get_process_info() -> Dict[str, Any]:
    """
    Get current process information.
    
    Returns:
        Dictionary with process information
    """
    import psutil
    
    process = psutil.Process()
    
    return {
        "pid": process.pid,
        "name": process.name(),
        "status": process.status(),
        "cpu_percent": process.cpu_percent(),
        "memory_percent": process.memory_percent(),
        "memory_info": format_bytes(process.memory_info().rss),
        "num_threads": process.num_threads(),
        "num_handles": process.num_handles() if hasattr(process, 'num_handles') else 0,
        "create_time": datetime.fromtimestamp(process.create_time()).isoformat(),
    }


def wait_for_condition(
    condition: Callable[[], bool],
    timeout: float = 30.0,
    interval: float = 0.1,
    error_message: str = "Condition not met within timeout"
) -> bool:
    """
    Wait for a condition to become true.
    
    Args:
        condition: Function that returns bool
        timeout: Maximum wait time in seconds
        interval: Check interval in seconds
        error_message: Error message if timeout
        
    Returns:
        True if condition met, False otherwise
    """
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        if condition():
            return True
        time.sleep(interval)
    
    logger(level="WARNING", message=error_message)
    return False


def async_wait_for_condition(
    condition: Callable[[], Any],
    timeout: float = 30.0,
    interval: float = 0.1,
    error_message: str = "Condition not met within timeout"
) -> Any:
    """
    Async wait for a condition to become true.
    
    Args:
        condition: Async function that returns bool
        timeout: Maximum wait time in seconds
        interval: Check interval in seconds
        error_message: Error message if timeout
        
    Returns:
        True if condition met, False otherwise
    """
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        if await condition():
            return True
        await asyncio.sleep(interval)
    
    logger(level="WARNING", message=error_message)
    return False


def debounce(wait: float = 0.5) -> Callable:
    """
    Decorator to debounce function calls.
    
    Args:
        wait: Wait time in seconds
        
    Returns:
        Decorated function
    """
    def decorator(func: F) -> F:
        last_called = [0.0]
        timer = [None]
        
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            def debounced() -> None:
                timer[0] = None
                return func(*args, **kwargs)
            
            current_time = time.time()
            if current_time - last_called[0] >= wait:
                last_called[0] = current_time
                if timer[0] is not None:
                    timer[0].cancel()
                timer[0] = threading.Timer(wait, debounced)
                timer[0].start()
        
        return wrapper  # type: ignore
    
    return decorator


def throttle(wait: float = 1.0) -> Callable:
    """
    Decorator to throttle function calls.
    
    Args:
        wait: Minimum time between calls in seconds
        
    Returns:
        Decorated function
    """
    def decorator(func: F) -> F:
        last_called = [0.0]
        lock = threading.Lock()
        
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            with lock:
                current_time = time.time()
                if current_time - last_called[0] >= wait:
                    last_called[0] = current_time
                    return func(*args, **kwargs)
                return None
        
        return wrapper  # type: ignore
    
    return decorator


def memoize(func: F) -> F:
    """
    Decorator to memoize function results.
    
    Args:
        func: Function to memoize
        
    Returns:
        Decorated function
    """
    cache = {}
    
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        key = (args, frozenset(kwargs.items()))
        
        if key not in cache:
            cache[key] = func(*args, **kwargs)
        
        return cache[key]
    
    wrapper.cache = cache  # type: ignore
    return wrapper  # type: ignore


def ignore_exceptions(*exceptions: Exception) -> Callable:
    """
    Decorator to ignore specified exceptions.
    
    Args:
        *exceptions: Exceptions to ignore
        
    Returns:
        Decorated function
    """
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            try:
                return func(*args, **kwargs)
            except exceptions:
                return None
        
        return wrapper  # type: ignore
    
    return decorator


def timeout(seconds: float = 30.0) -> Callable:
    """
    Decorator to add timeout to function execution.
    
    Args:
        seconds: Timeout in seconds
        
    Returns:
        Decorated function
    """
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            import signal
            
            def timeout_handler(signum, frame):
                raise TimeoutError(f"Function {func.__name__} timed out after {seconds} seconds")
            
            # Set the signal handler
            signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(int(seconds))
            
            try:
                result = func(*args, **kwargs)
            finally:
                signal.alarm(0)
            
            return result
        
        return wrapper  # type: ignore
    
    return decorator


def validate_type(value: Any, expected_type: type, name: str = "value") -> None:
    """
    Validate that a value is of the expected type.
    
    Args:
        value: Value to validate
        expected_type: Expected type
        name: Name of the value for error message
        
    Raises:
        TypeError: If value is not of expected type
    """
    if not isinstance(value, expected_type):
        raise TypeError(f"{name} must be of type {expected_type.__name__}, got {type(value).__name__}")


def validate_range(value: float, min_value: float, max_value: float, name: str = "value") -> None:
    """
    Validate that a value is within a range.
    
    Args:
        value: Value to validate
        min_value: Minimum value
        max_value: Maximum value
        name: Name of the value for error message
        
    Raises:
        ValueError: If value is outside range
    """
    if not min_value <= value <= max_value:
        raise ValueError(f"{name} must be between {min_value} and {max_value}, got {value}")


def validate_length(value: Any, min_length: int, max_length: int, name: str = "value") -> None:
    """
    Validate that a value has length within range.
    
    Args:
        value: Value to validate
        min_length: Minimum length
        max_length: Maximum length
        name: Name of the value for error message
        
    Raises:
        ValueError: If value length is outside range
    """
    length = len(value)
    if not min_length <= length <= max_length:
        raise ValueError(f"{name} length must be between {min_length} and {max_length}, got {length}")


def validate_required(value: Any, name: str = "value") -> None:
    """
    Validate that a value is not None or empty.
    
    Args:
        value: Value to validate
        name: Name of the value for error message
        
    Raises:
        ValueError: If value is None or empty
    """
    if value is None:
        raise ValueError(f"{name} is required")
    
    if isinstance(value, (str, list, dict)) and len(value) == 0:
        raise ValueError(f"{name} cannot be empty")


def validate_inclusion(value: Any, allowed_values: List[Any], name: str = "value") -> None:
    """
    Validate that a value is in the allowed list.
    
    Args:
        value: Value to validate
        allowed_values: List of allowed values
        name: Name of the value for error message
        
    Raises:
        ValueError: If value is not in allowed list
    """
    if value not in allowed_values:
        raise ValueError(f"{name} must be one of {allowed_values}, got {value}")


def validate_exclusion(value: Any, forbidden_values: List[Any], name: str = "value") -> None:
    """
    Validate that a value is not in the forbidden list.
    
    Args:
        value: Value to validate
        forbidden_values: List of forbidden values
        name: Name of the value for error message
        
    Raises:
        ValueError: If value is in forbidden list
    """
    if value in forbidden_values:
        raise ValueError(f"{name} cannot be one of {forbidden_values}, got {value}")


def validate_regex(value: str, pattern: str, name: str = "value") -> None:
    """
    Validate that a string matches a regex pattern.
    
    Args:
        value: String to validate
        pattern: Regex pattern
        name: Name of the value for error message
        
    Raises:
        ValueError: If value does not match pattern
    """
    if not re.match(pattern, value):
        raise ValueError(f"{name} does not match pattern {pattern}")


def validate_format(value: str, format_type: str, name: str = "value") -> None:
    """
    Validate that a string matches a specific format.
    
    Args:
        value: String to validate
        format_type: Format type (email, phone, url, uuid, etc.)
        name: Name of the value for error message
        
    Raises:
        ValueError: If value does not match format
    """
    formats = {
        "email": validate_email,
        "phone": validate_phone,
        "uuid": lambda x: bool(re.match(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$', x)),
        "url": lambda x: bool(re.match(r'^https?://', x)),
        "ipv4": lambda x: bool(re.match(r'^(\d{1,3}\.){3}\d{1,3}$', x)),
        "ipv6": lambda x: bool(re.match(r'^([0-9a-fA-F]{0,4}:){7}[0-9a-fA-F]{0,4}$', x)),
    }
    
    if format_type not in formats:
        raise ValueError(f"Unknown format type: {format_type}")
    
    if not formats[format_type](value):
        raise ValueError(f"{name} must be a valid {format_type}")


# Export all functions and classes
__all__ = [
    # Classes and Enums
    "StatusCode",
    "ErrorMessages",
    "SuccessMessages",
    "DataFormats",
    "FileExtensions",
    "SupportedLanguages",
    "TimeZones",
    "Currencies",
    "Categories",
    "classproperty",
    # Logging and timing
    "logger",
    "get_timestamp",
    "generate_id",
    "generate_uuid",
    "measure_time",
    "context_timer",
    # Validation
    "validate_email",
    "validate_phone",
    "sanitize_string",
    "validate_type",
    "validate_range",
    "validate_length",
    "validate_required",
    "validate_inclusion",
    "validate_exclusion",
    "validate_regex",
    "validate_format",
    # Formatting
    "format_bytes",
    "format_duration",
    "format_number",
    "format_currency",
    "format_percent",
    # String manipulation
    "truncate_string",
    "clean_string",
    "normalize_string",
    "slugify",
    "camel_case",
    "snake_case",
    "kebab_case",
    "pascal_case",
    "generate_random_string",
    "levenshtein_distance",
    "similarity_score",
    # Extraction
    "extract_emails",
    "extract_urls",
    "extract_phone_numbers",
    "extract_dates",
    "extract_numbers",
    "extract_currency",
    # Math
    "calculate_percentage",
    "calculate_average",
    "calculate_median",
    "calculate_mode",
    "calculate_std_dev",
    "calculate_variance",
    "round_number",
    "clamp",
    "normalize",
    "denormalize",
    "interpolate",
    "extrapolate",
    # Decorators
    "retry",
    "async_retry",
    "rate_limit",
    "cache",
    "handle_exceptions",
    "singleton",
    "debounce",
    "throttle",
    "memoize",
    "ignore_exceptions",
    "timeout",
    # Data structures
    "chunk_list",
    "flatten_list",
    "merge_dicts",
    "deep_merge_dicts",
    "get_nested_value",
    "set_nested_value",
    "remove_none_values",
    # Utilities
    "convert_to_bool",
    "hash_string",
    "encode_base64",
    "decode_base64",
    "get_system_info",
    "get_process_info",
    "wait_for_condition",
    "async_wait_for_condition",
]
