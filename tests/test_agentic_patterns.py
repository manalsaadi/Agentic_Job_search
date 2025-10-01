"""Test suite for Agentic Design Patterns implementation"""

import pytest
import asyncio
from datetime import datetime, timedelta
from unittest.mock import Mock, AsyncMock, patch

from agents.base_agent import BaseAgent
from agents.agent_coordinator import AgentCoordinator, AgentCapability, Task, TaskPriority
from agents.memory_system import AgentMemoryManager, MemoryType
from agents.error_handling import ResilientAgent, ErrorHandler, RecoveryStrategy, RecoveryRule
from agents.performance_monitor import MonitoredAgent, PerformanceMonitor


class MockAgent(BaseAgent):
    """Mock agent for testing"""
    
    def __init__(self, name: str = "test_agent"):
        super().__init__(name)
        self.process_calls = []
    
    async def process(self, *args, **kwargs):
        """Mock process method"""
        self.process_calls.append((args, kwargs))
        return {"result": "success", "args": args, "kwargs": kwargs}
    
    async def test_method(self, value: int) -> int:
        """Test method for coordination"""
        return value * 2
    
    async def failing_method(self):
        """Method that always fails for testing error handling"""
        raise ValueError("Test error")


class TestBaseAgent:
    """Test the base agent functionality"""
    
    @pytest.mark.asyncio
    async def test_agent_initialization(self):
        """Test agent initialization"""
        agent = MockAgent("test")
        assert agent.name == "test"
        assert not agent._is_initialized
        
        await agent.initialize()
        assert agent._is_initialized
    
    @pytest.mark.asyncio
    async def test_memory_integration(self):
        """Test memory system integration"""
        agent = MockAgent("memory_test")
        await agent.initialize()
        
        # Test remembering and recalling
        memory_id = await agent.remember("test_key", "test_value")
        assert memory_id is not None
        
        recalled_value = await agent.recall("test_key")
        assert recalled_value == "test_value"
    
    @pytest.mark.asyncio
    async def test_context_management(self):
        """Test working context management"""
        agent = MockAgent("context_test")
        await agent.initialize()
        
        context = await agent.get_context()
        assert isinstance(context, dict)
        assert "current_task" in context


class TestAgentCoordinator:
    """Test the agent coordinator"""
    
    @pytest.fixture
    def coordinator(self):
        """Create a coordinator for testing"""
        return AgentCoordinator(max_concurrent_tasks=2)
    
    @pytest.mark.asyncio
    async def test_agent_registration(self, coordinator):
        """Test agent registration"""
        agent = MockAgent("coord_test")
        capabilities = [
            AgentCapability(
                name="test_capability",
                methods=["test_method"],
                description="Test capability"
            )
        ]
        
        coordinator.register_agent(agent, capabilities)
        
        assert agent.name in coordinator.registry.agents
        assert len(coordinator.registry.capabilities[agent.name]) == 1
    
    @pytest.mark.asyncio
    async def test_capability_discovery(self, coordinator):
        """Test capability-based agent discovery"""
        agent = MockAgent("discovery_test")
        capabilities = [
            AgentCapability(
                name="math_operations",
                methods=["test_method"],
                description="Math operations",
                priority=2
            )
        ]
        
        coordinator.register_agent(agent, capabilities)
        
        found_agent = coordinator.registry.find_agent_for_capability("math_operations")
        assert found_agent == agent.name
    
    @pytest.mark.asyncio
    async def test_task_execution(self, coordinator):
        """Test task execution through coordinator"""
        agent = MockAgent("task_test")
        capabilities = [
            AgentCapability(
                name="test_ops",
                methods=["test_method"],
                description="Test operations"
            )
        ]
        
        coordinator.register_agent(agent, capabilities)
        await coordinator.start()
        
        try:
            task_id = await coordinator.execute_task(
                "task_test",
                "test_method",
                42,
                priority=TaskPriority.HIGH
            )
            
            result = await coordinator.wait_for_task(task_id, timeout=5)
            assert result == 84  # 42 * 2
        
        finally:
            await coordinator.stop()


class TestMemorySystem:
    """Test the memory management system"""
    
    @pytest.mark.asyncio
    async def test_memory_manager_creation(self):
        """Test memory manager creation"""
        manager = AgentMemoryManager("test_agent")
        assert manager.agent_name == "test_agent"
    
    @pytest.mark.asyncio
    async def test_memory_storage_and_retrieval(self):
        """Test storing and retrieving memories"""
        manager = AgentMemoryManager("memory_test")
        
        # Store a memory
        memory_id = await manager.remember(
            content="Test memory content",
            memory_type=MemoryType.SHORT_TERM,
            importance=0.8,
            tags=["test", "important"]
        )
        
        assert memory_id is not None
        
        # Retrieve the memory
        memory = await manager.recall(memory_id=memory_id)
        assert memory is not None
        assert memory.content == "Test memory content"
        assert memory.importance == 0.8
        assert "test" in memory.tags
    
    @pytest.mark.asyncio
    async def test_memory_querying(self):
        """Test memory querying by criteria"""
        manager = AgentMemoryManager("query_test")
        
        # Store multiple memories
        await manager.remember("Content 1", MemoryType.SHORT_TERM, tags=["tag1"])
        await manager.remember("Content 2", MemoryType.WORKING, tags=["tag2"])
        await manager.remember("Content 3", MemoryType.SHORT_TERM, tags=["tag1", "tag2"])
        
        # Query by memory type
        short_term_memories = await manager.recall(memory_type=MemoryType.SHORT_TERM)
        assert len(short_term_memories) == 2
        
        # Query by tags
        tag1_memories = await manager.recall(tags=["tag1"])
        assert len(tag1_memories) == 2
    
    @pytest.mark.asyncio
    async def test_working_context(self):
        """Test working context management"""
        manager = AgentMemoryManager("context_test")
        
        # Start a task
        await manager.start_task("Test task description")
        
        # Update working memory
        await manager.update_working_memory("current_data", {"key": "value"})
        
        # Get working context
        context = await manager.get_working_context()
        assert context["current_task"] == "Test task description"
        assert "current_data" in str(context["active_data"])


class TestErrorHandling:
    """Test error handling and recovery"""
    
    def test_error_handler_creation(self):
        """Test error handler creation"""
        handler = ErrorHandler("test_agent")
        assert handler.agent_name == "test_agent"
        assert len(handler.recovery_rules) > 0  # Should have default rules
    
    @pytest.mark.asyncio
    async def test_error_recovery_retry(self):
        """Test retry recovery strategy"""
        handler = ErrorHandler("retry_test")
        
        # Add a retry rule for ValueError
        handler.add_recovery_rule(RecoveryRule(
            error_type=ValueError,
            strategy=RecoveryStrategy.RETRY,
            max_retries=2,
            retry_delay=0.1
        ))
        
        # Mock operation that fails first time, succeeds second time
        call_count = 0
        
        def mock_operation():
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise ValueError("First attempt fails")
            return "Success"
        
        # Test recovery
        result = await handler.handle_error(
            ValueError("Test error"),
            mock_operation
        )
        
        assert result == "Success"
        assert call_count == 2
    
    def test_resilient_agent_mixin(self):
        """Test ResilientAgent mixin"""
        
        class TestResilientAgent(MockAgent, ResilientAgent):
            def __init__(self):
                MockAgent.__init__(self, "resilient_test")
                ResilientAgent.__init__(self)
        
        agent = TestResilientAgent()
        assert hasattr(agent, 'error_handler')
        assert hasattr(agent, 'execute_with_recovery')


class TestPerformanceMonitoring:
    """Test performance monitoring"""
    
    def test_performance_monitor_creation(self):
        """Test performance monitor creation"""
        monitor = PerformanceMonitor("test_agent")
        assert monitor.agent_name == "test_agent"
    
    def test_task_tracking(self):
        """Test task execution tracking"""
        monitor = PerformanceMonitor("tracking_test")
        
        # Start a task
        monitor.start_task("task_1", "test_method")
        assert "task_1" in monitor.active_tasks
        
        # End the task
        execution = monitor.end_task("task_1", success=True)
        assert execution is not None
        assert execution.success is True
        assert "task_1" not in monitor.active_tasks
    
    def test_performance_summary(self):
        """Test performance summary generation"""
        monitor = PerformanceMonitor("summary_test")
        
        # Simulate some task executions
        monitor.start_task("task_1", "method_1")
        monitor.end_task("task_1", success=True)
        
        monitor.start_task("task_2", "method_2") 
        monitor.end_task("task_2", success=False, error_message="Test error")
        
        # Get summary
        summary = monitor.get_performance_summary()
        assert summary["agent_name"] == "summary_test"
        assert summary["task_statistics"]["total_tasks"] == 2
        assert summary["task_statistics"]["successful_tasks"] == 1
        assert summary["task_statistics"]["failed_tasks"] == 1
    
    def test_monitored_agent_mixin(self):
        """Test MonitoredAgent mixin"""
        
        class TestMonitoredAgent(MockAgent, MonitoredAgent):
            def __init__(self):
                MockAgent.__init__(self, "monitored_test")
                MonitoredAgent.__init__(self)
        
        agent = TestMonitoredAgent()
        assert hasattr(agent, 'performance_monitor')
        assert hasattr(agent, 'get_performance_summary')


class TestIntegratedSystem:
    """Test the complete integrated agentic system"""
    
    @pytest.mark.asyncio
    async def test_full_system_integration(self):
        """Test complete system with all agentic patterns"""
        
        class FullAgent(MockAgent, ResilientAgent, MonitoredAgent):
            def __init__(self, name: str):
                MockAgent.__init__(self, name)
                ResilientAgent.__init__(self)
                MonitoredAgent.__init__(self)
        
        # Create coordinator and agent
        coordinator = AgentCoordinator(max_concurrent_tasks=2)
        agent = FullAgent("integrated_test")
        
        # Initialize agent
        await agent.initialize()
        
        # Register agent with capabilities
        capabilities = [
            AgentCapability(
                name="integrated_ops",
                methods=["test_method", "process"],
                description="Integrated operations"
            )
        ]
        coordinator.register_agent(agent, capabilities)
        
        # Start coordinator
        await coordinator.start()
        
        try:
            # Execute task with all patterns active
            task_id = await coordinator.execute_task(
                "integrated_test",
                "test_method",
                21
            )
            
            result = await coordinator.wait_for_task(task_id, timeout=5)
            assert result == 42
            
            # Verify memory was used
            context = await agent.get_context()
            assert context is not None
            
            # Verify performance was tracked
            perf_summary = agent.get_performance_summary()
            assert perf_summary["task_statistics"]["total_tasks"] >= 1
            
            # Test error handling
            result = await agent.execute_with_recovery(
                agent.test_method,
                None,
                10
            )
            assert result == 20
        
        finally:
            await coordinator.stop()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])