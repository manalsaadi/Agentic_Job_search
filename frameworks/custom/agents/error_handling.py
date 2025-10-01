"""Agent Error Handling and Recovery System"""

from typing import Dict, List, Any, Optional, Callable, Type
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
import asyncio
import traceback
from abc import ABC, abstractmethod

from utils.logger import get_logger


class ErrorSeverity(Enum):
    """Error severity levels"""
    LOW = "low"           # Minor issues, can continue
    MEDIUM = "medium"     # Significant issues, retry recommended  
    HIGH = "high"         # Major issues, human intervention may be needed
    CRITICAL = "critical" # System failure, immediate attention required


class RecoveryStrategy(Enum):
    """Recovery strategies for different error types"""
    RETRY = "retry"                    # Retry the operation
    FALLBACK = "fallback"             # Use fallback method
    SKIP = "skip"                     # Skip and continue
    ESCALATE = "escalate"             # Escalate to human or other agent
    RESTART = "restart"               # Restart the agent
    GRACEFUL_DEGRADATION = "degrade"  # Reduce functionality


@dataclass
class ErrorRecord:
    """Record of an error occurrence"""
    id: str
    agent_name: str
    error_type: str
    message: str
    severity: ErrorSeverity
    timestamp: datetime = field(default_factory=datetime.now)
    traceback: Optional[str] = None
    context: Dict[str, Any] = field(default_factory=dict)
    recovery_attempted: Optional[RecoveryStrategy] = None
    recovery_successful: bool = False
    retry_count: int = 0
    resolved: bool = False


@dataclass
class RecoveryRule:
    """Rule for handling specific error types"""
    error_type: Type[Exception]
    strategy: RecoveryStrategy
    max_retries: int = 3
    retry_delay: float = 1.0
    fallback_method: Optional[str] = None
    escalation_threshold: int = 5
    custom_handler: Optional[Callable] = None


class ErrorHandler:
    """Handles errors and executes recovery strategies"""
    
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.logger = get_logger(f"error_handler.{agent_name}")
        self.error_history: List[ErrorRecord] = []
        self.recovery_rules: Dict[Type[Exception], RecoveryRule] = {}
        self._setup_default_rules()
    
    def _setup_default_rules(self) -> None:
        """Setup default error recovery rules"""
        self.add_recovery_rule(RecoveryRule(
            error_type=ConnectionError,
            strategy=RecoveryStrategy.RETRY,
            max_retries=3,
            retry_delay=2.0
        ))
        
        self.add_recovery_rule(RecoveryRule(
            error_type=TimeoutError,
            strategy=RecoveryStrategy.RETRY,
            max_retries=2,
            retry_delay=5.0
        ))
        
        self.add_recovery_rule(RecoveryRule(
            error_type=ValueError,
            strategy=RecoveryStrategy.FALLBACK,
            max_retries=1
        ))
        
        self.add_recovery_rule(RecoveryRule(
            error_type=FileNotFoundError,
            strategy=RecoveryStrategy.ESCALATE,
            max_retries=0
        ))
        
        self.add_recovery_rule(RecoveryRule(
            error_type=MemoryError,
            strategy=RecoveryStrategy.GRACEFUL_DEGRADATION,
            max_retries=0
        ))
    
    def add_recovery_rule(self, rule: RecoveryRule) -> None:
        """Add a recovery rule for a specific error type"""
        self.recovery_rules[rule.error_type] = rule
        self.logger.debug(f"Added recovery rule for {rule.error_type.__name__}: {rule.strategy.value}")
    
    def _get_error_severity(self, error: Exception) -> ErrorSeverity:
        """Determine error severity based on type and context"""
        error_type = type(error)
        
        # Critical errors
        if error_type in [MemoryError, SystemError, KeyboardInterrupt]:
            return ErrorSeverity.CRITICAL
        
        # High severity errors
        if error_type in [FileNotFoundError, PermissionError, ImportError]:
            return ErrorSeverity.HIGH
        
        # Medium severity errors  
        if error_type in [ConnectionError, TimeoutError, OSError]:
            return ErrorSeverity.MEDIUM
        
        # Low severity errors (default)
        return ErrorSeverity.LOW
    
    def _find_recovery_rule(self, error: Exception) -> Optional[RecoveryRule]:
        """Find the best recovery rule for an error"""
        error_type = type(error)
        
        # Check for exact match first
        if error_type in self.recovery_rules:
            return self.recovery_rules[error_type]
        
        # Check for base class matches
        for rule_error_type, rule in self.recovery_rules.items():
            if isinstance(error, rule_error_type):
                return rule
        
        return None
    
    async def handle_error(
        self,
        error: Exception,
        operation: Callable,
        context: Optional[Dict[str, Any]] = None,
        *args,
        **kwargs
    ) -> Any:
        """Handle an error and attempt recovery"""
        error_id = f"{self.agent_name}_{datetime.now().timestamp()}"
        context = context or {}
        
        # Create error record
        error_record = ErrorRecord(
            id=error_id,
            agent_name=self.agent_name,
            error_type=type(error).__name__,
            message=str(error),
            severity=self._get_error_severity(error),
            traceback=traceback.format_exc(),
            context=context
        )
        
        self.error_history.append(error_record)
        self.logger.error(f"Error occurred: {error_record.message}")
        
        # Find recovery rule
        recovery_rule = self._find_recovery_rule(error)
        if not recovery_rule:
            self.logger.warning(f"No recovery rule found for {type(error).__name__}")
            raise error
        
        # Execute recovery strategy
        return await self._execute_recovery(error_record, recovery_rule, operation, *args, **kwargs)
    
    async def _execute_recovery(
        self,
        error_record: ErrorRecord,
        rule: RecoveryRule,
        operation: Callable,
        *args,
        **kwargs
    ) -> Any:
        """Execute the recovery strategy"""
        error_record.recovery_attempted = rule.strategy
        
        try:
            if rule.strategy == RecoveryStrategy.RETRY:
                return await self._retry_operation(error_record, rule, operation, *args, **kwargs)
            
            elif rule.strategy == RecoveryStrategy.FALLBACK:
                return await self._fallback_operation(error_record, rule, operation, *args, **kwargs)
            
            elif rule.strategy == RecoveryStrategy.SKIP:
                self.logger.info(f"Skipping operation due to error: {error_record.message}")
                return None
            
            elif rule.strategy == RecoveryStrategy.ESCALATE:
                await self._escalate_error(error_record, rule)
                raise Exception(f"Error escalated: {error_record.message}")
            
            elif rule.strategy == RecoveryStrategy.GRACEFUL_DEGRADATION:
                return await self._graceful_degradation(error_record, rule, operation, *args, **kwargs)
            
            else:
                self.logger.error(f"Unknown recovery strategy: {rule.strategy}")
                raise Exception(f"Unknown recovery strategy: {rule.strategy}")
        
        except Exception as recovery_error:
            error_record.recovery_successful = False
            self.logger.error(f"Recovery failed: {str(recovery_error)}")
            raise recovery_error
    
    async def _retry_operation(
        self,
        error_record: ErrorRecord,
        rule: RecoveryRule,
        operation: Callable,
        *args,
        **kwargs
    ) -> Any:
        """Retry the operation with exponential backoff"""
        for attempt in range(rule.max_retries):
            error_record.retry_count = attempt + 1
            self.logger.info(f"Retrying operation (attempt {attempt + 1}/{rule.max_retries})")
            
            # Wait with exponential backoff
            if attempt > 0:
                delay = rule.retry_delay * (2 ** (attempt - 1))
                await asyncio.sleep(delay)
            
            try:
                if asyncio.iscoroutinefunction(operation):
                    result = await operation(*args, **kwargs)
                else:
                    result = operation(*args, **kwargs)
                
                error_record.recovery_successful = True
                error_record.resolved = True
                self.logger.info(f"Operation succeeded on retry {attempt + 1}")
                return result
            
            except Exception as retry_error:
                if attempt == rule.max_retries - 1:  # Last attempt
                    self.logger.error(f"All retry attempts failed: {str(retry_error)}")
                    raise retry_error
                else:
                    self.logger.warning(f"Retry {attempt + 1} failed: {str(retry_error)}")
    
    async def _fallback_operation(
        self,
        error_record: ErrorRecord,
        rule: RecoveryRule,
        operation: Callable,
        *args,
        **kwargs
    ) -> Any:
        """Execute fallback method"""
        if not rule.fallback_method:
            self.logger.error("No fallback method specified")
            raise Exception("No fallback method available")
        
        self.logger.info(f"Executing fallback method: {rule.fallback_method}")
        
        # This would need to be implemented based on the specific agent
        # For now, return a safe default or None
        error_record.recovery_successful = True
        return None
    
    async def _escalate_error(self, error_record: ErrorRecord, rule: RecoveryRule) -> None:
        """Escalate error to higher authority or human intervention"""
        self.logger.critical(f"Escalating error: {error_record.message}")
        
        # In a real system, this might:
        # - Send notification to administrators
        # - Create support ticket
        # - Notify other agents
        # - Log to monitoring system
        
        # For now, just log the escalation
        error_record.recovery_successful = False
    
    async def _graceful_degradation(
        self,
        error_record: ErrorRecord,
        rule: RecoveryRule,
        operation: Callable,
        *args,
        **kwargs
    ) -> Any:
        """Implement graceful degradation"""
        self.logger.info("Implementing graceful degradation")
        
        # Return a simplified result or safe default
        error_record.recovery_successful = True
        return {"status": "degraded", "message": "Operating with reduced functionality"}
    
    def get_error_statistics(self) -> Dict[str, Any]:
        """Get error statistics for this agent"""
        if not self.error_history:
            return {"total_errors": 0, "error_rate": 0.0}
        
        total_errors = len(self.error_history)
        resolved_errors = sum(1 for err in self.error_history if err.resolved)
        
        # Group by error type
        error_types = {}
        for error in self.error_history:
            error_type = error.error_type
            if error_type not in error_types:
                error_types[error_type] = 0
            error_types[error_type] += 1
        
        # Get recent errors (last 24 hours)
        recent_cutoff = datetime.now() - timedelta(hours=24)
        recent_errors = [err for err in self.error_history if err.timestamp > recent_cutoff]
        
        return {
            "total_errors": total_errors,
            "resolved_errors": resolved_errors,
            "resolution_rate": resolved_errors / total_errors if total_errors > 0 else 0.0,
            "error_types": error_types,
            "recent_errors": len(recent_errors),
            "most_common_error": max(error_types.items(), key=lambda x: x[1])[0] if error_types else None
        }
    
    def clear_old_errors(self, max_age_hours: int = 168) -> int:  # Default: 1 week
        """Clear old error records"""
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
        initial_count = len(self.error_history)
        
        self.error_history = [
            err for err in self.error_history 
            if err.timestamp > cutoff_time
        ]
        
        cleared_count = initial_count - len(self.error_history)
        if cleared_count > 0:
            self.logger.info(f"Cleared {cleared_count} old error records")
        
        return cleared_count


class ResilientAgent(ABC):
    """Mixin class that adds error handling and recovery to agents"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.error_handler = ErrorHandler(self.name if hasattr(self, 'name') else 'unknown')
    
    async def execute_with_recovery(
        self,
        operation: Callable,
        context: Optional[Dict[str, Any]] = None,
        *args,
        **kwargs
    ) -> Any:
        """Execute an operation with automatic error handling and recovery"""
        try:
            if asyncio.iscoroutinefunction(operation):
                return await operation(*args, **kwargs)
            else:
                return operation(*args, **kwargs)
        except Exception as e:
            return await self.error_handler.handle_error(e, operation, context, *args, **kwargs)
    
    def add_recovery_rule(self, rule: RecoveryRule) -> None:
        """Add a custom recovery rule"""
        self.error_handler.add_recovery_rule(rule)
    
    def get_error_stats(self) -> Dict[str, Any]:
        """Get error statistics"""
        return self.error_handler.get_error_statistics()