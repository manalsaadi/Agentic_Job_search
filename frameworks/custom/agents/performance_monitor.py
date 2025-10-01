"""Agent Performance Monitoring and Analytics"""

from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
import time
import asyncio
from collections import defaultdict, deque
import statistics

from utils.logger import get_logger


class MetricType(Enum):
    """Types of performance metrics"""
    RESPONSE_TIME = "response_time"
    SUCCESS_RATE = "success_rate"
    THROUGHPUT = "throughput"
    ERROR_RATE = "error_rate"
    RESOURCE_USAGE = "resource_usage"
    TASK_COMPLETION = "task_completion"
    USER_SATISFACTION = "user_satisfaction"


@dataclass
class PerformanceMetric:
    """Individual performance metric"""
    name: str
    value: float
    metric_type: MetricType
    timestamp: datetime = field(default_factory=datetime.now)
    tags: Dict[str, str] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TaskExecution:
    """Record of a task execution"""
    task_id: str
    agent_name: str
    method_name: str
    start_time: datetime
    end_time: Optional[datetime] = None
    duration: Optional[float] = None
    success: bool = True
    error_message: Optional[str] = None
    input_size: Optional[int] = None
    output_size: Optional[int] = None
    memory_usage: Optional[float] = None
    cpu_usage: Optional[float] = None


class PerformanceMonitor:
    """Monitors and analyzes agent performance"""
    
    def __init__(self, agent_name: str, window_size: int = 1000):
        self.agent_name = agent_name
        self.logger = get_logger(f"performance.{agent_name}")
        self.window_size = window_size
        
        # Metrics storage
        self.metrics: Dict[str, deque] = defaultdict(lambda: deque(maxlen=window_size))
        self.task_executions: deque[TaskExecution] = deque(maxlen=window_size)
        
        # Real-time tracking
        self.active_tasks: Dict[str, TaskExecution] = {}
        self.counters: Dict[str, int] = defaultdict(int)
        
        # Thresholds and alerts
        self.thresholds = {
            MetricType.RESPONSE_TIME: 30.0,  # 30 seconds
            MetricType.ERROR_RATE: 0.05,     # 5%
            MetricType.SUCCESS_RATE: 0.95,   # 95%
            MetricType.THROUGHPUT: 1.0       # 1 task per second minimum
        }
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive performance summary"""
        return {
            "agent_name": self.agent_name,
            "total_tasks": len(self.task_executions),
            "active_tasks": len(self.active_tasks),
            "counters": dict(self.counters)
        }


class MonitoredAgent:
    """Mixin class that adds performance monitoring to agents"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        agent_name = self.name if hasattr(self, 'name') else 'unknown'
        self.performance_monitor = PerformanceMonitor(agent_name)
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary"""
        return self.performance_monitor.get_performance_summary()