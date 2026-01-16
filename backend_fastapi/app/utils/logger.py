"""
Logging utility for performance monitoring and debugging
"""
import structlog
import time
from functools import wraps
from typing import Callable, Any
import sys

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer()
    ],
    wrapper_class=structlog.make_filtering_bound_logger(20),  # INFO level
    context_class=dict,
    logger_factory=structlog.PrintLoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()


def log_performance(func: Callable) -> Callable:
    """Decorator to log function execution time and performance metrics"""
    @wraps(func)
    async def async_wrapper(*args, **kwargs):
        start_time = time.time()
        func_name = f"{func.__module__}.{func.__name__}"
        
        try:
            result = await func(*args, **kwargs)
            execution_time = time.time() - start_time
            
            logger.info(
                "function_execution",
                function=func_name,
                execution_time=execution_time,
                status="success"
            )
            return result
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(
                "function_execution",
                function=func_name,
                execution_time=execution_time,
                status="error",
                error=str(e),
                error_type=type(e).__name__
            )
            raise
    
    @wraps(func)
    def sync_wrapper(*args, **kwargs):
        start_time = time.time()
        func_name = f"{func.__module__}.{func.__name__}"
        
        try:
            result = func(*args, **kwargs)
            execution_time = time.time() - start_time
            
            logger.info(
                "function_execution",
                function=func_name,
                execution_time=execution_time,
                status="success"
            )
            return result
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(
                "function_execution",
                function=func_name,
                execution_time=execution_time,
                status="error",
                error=str(e),
                error_type=type(e).__name__
            )
            raise
    
    # Return appropriate wrapper based on function type
    import asyncio
    if asyncio.iscoroutinefunction(func):
        return async_wrapper
    return sync_wrapper

