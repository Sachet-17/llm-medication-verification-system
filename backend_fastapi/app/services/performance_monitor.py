"""
Performance monitoring service for tracking metrics
"""
import time
from typing import Dict, Any, Optional
from datetime import datetime
from app.utils.logger import logger
from shared.schemas import PerformanceMetrics


class PerformanceMonitor:
    """Monitor and track performance metrics"""
    
    def __init__(self):
        self.metrics: list[PerformanceMetrics] = []
        self.enabled = True
    
    def track_request(
        self,
        endpoint: str,
        method: str,
        response_time: float,
        status_code: int,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Track API request metrics"""
        if not self.enabled:
            return
        
        metric = PerformanceMetrics(
            endpoint=endpoint,
            method=method,
            response_time=response_time,
            status_code=status_code,
            metadata=metadata or {}
        )
        
        self.metrics.append(metric)
        logger.info(
            "api_request",
            endpoint=endpoint,
            method=method,
            response_time=response_time,
            status_code=status_code,
            **metadata or {}
        )
    
    def get_average_response_time(self, endpoint: Optional[str] = None) -> float:
        """Get average response time for an endpoint or all endpoints"""
        if not self.metrics:
            return 0.0
        
        filtered_metrics = (
            [m for m in self.metrics if m.endpoint == endpoint]
            if endpoint
            else self.metrics
        )
        
        if not filtered_metrics:
            return 0.0
        
        return sum(m.response_time for m in filtered_metrics) / len(filtered_metrics)
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get summary of all performance metrics"""
        if not self.metrics:
            return {"total_requests": 0}
        
        total_requests = len(self.metrics)
        avg_response_time = self.get_average_response_time()
        success_count = sum(1 for m in self.metrics if 200 <= m.status_code < 300)
        error_count = total_requests - success_count
        
        return {
            "total_requests": total_requests,
            "average_response_time": avg_response_time,
            "success_rate": success_count / total_requests if total_requests > 0 else 0,
            "error_count": error_count,
            "success_count": success_count
        }


# Global performance monitor instance
performance_monitor = PerformanceMonitor()

