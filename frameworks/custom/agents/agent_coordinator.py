"""Agent Coordinator - Manages multi-agent communication and task orchestration"""

from typing import Dict, List, Any, Optional, Union, Callable
import asyncio
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
import uuid

from agents.base_agent import BaseAgent
from utils.logger import get_logger


class TaskStatus(Enum):
    """Task execution status"""
    PENDING = "pending"
    RUNNING = "running" 
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskPriority(Enum):
    """Task priority levels"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class Task:
    """Represents a task in the multi-agent system"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    agent_name: str = ""
    method: str = ""
    args: tuple = field(default_factory=tuple)
    kwargs: Dict[str, Any] = field(default_factory=dict)
    priority: TaskPriority = TaskPriority.NORMAL
    status: TaskStatus = TaskStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Any] = None
    error: Optional[str] = None
    dependencies: List[str] = field(default_factory=list)  # Task IDs this task depends on
    callback: Optional[Callable] = None


@dataclass
class AgentCapability:
    """Describes what an agent can do"""
    name: str
    methods: List[str]
    description: str
    priority: int = 1  # Higher number = higher priority for this capability


class AgentRegistry:
    """Registry for managing agent discovery and capabilities"""
    
    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.capabilities: Dict[str, List[AgentCapability]] = {}
        self.logger = get_logger("agent.registry")
    
    def register_agent(self, agent: BaseAgent, capabilities: List[AgentCapability]) -> None:
        """Register an agent and its capabilities"""
        self.agents[agent.name] = agent
        self.capabilities[agent.name] = capabilities
        self.logger.info(f"Registered agent: {agent.name} with {len(capabilities)} capabilities")
    
    def unregister_agent(self, agent_name: str) -> None:
        """Unregister an agent"""
        if agent_name in self.agents:
            del self.agents[agent_name]
            del self.capabilities[agent_name]
            self.logger.info(f"Unregistered agent: {agent_name}")
    
    def find_agent_for_capability(self, capability: str) -> Optional[str]:
        """Find the best agent for a given capability"""
        best_agent = None
        best_priority = 0
        
        for agent_name, caps in self.capabilities.items():
            for cap in caps:
                if capability.lower() in cap.name.lower() or capability in cap.methods:
                    if cap.priority > best_priority:
                        best_priority = cap.priority
                        best_agent = agent_name
        
        return best_agent
    
    def get_agent(self, agent_name: str) -> Optional[BaseAgent]:
        """Get an agent by name"""
        return self.agents.get(agent_name)
    
    def list_agents(self) -> List[str]:
        """List all registered agents"""
        return list(self.agents.keys())
    
    def get_capabilities(self, agent_name: str) -> List[AgentCapability]:
        """Get capabilities for an agent"""
        return self.capabilities.get(agent_name, [])


class TaskQueue:
    """Priority-based task queue with dependency management"""
    
    def __init__(self):
        self.tasks: Dict[str, Task] = {}
        self.pending_tasks: List[str] = []  # Task IDs in priority order
        self.running_tasks: Dict[str, asyncio.Task] = {}
        self.completed_tasks: List[str] = []
        self.failed_tasks: List[str] = []
        self.logger = get_logger("task.queue")
    
    def add_task(self, task: Task) -> str:
        """Add a task to the queue"""
        self.tasks[task.id] = task
        self._insert_by_priority(task.id)
        self.logger.info(f"Added task {task.id}: {task.name}")
        return task.id
    
    def _insert_by_priority(self, task_id: str) -> None:
        """Insert task into pending queue maintaining priority order"""
        task = self.tasks[task_id]
        inserted = False
        
        for i, pending_id in enumerate(self.pending_tasks):
            pending_task = self.tasks[pending_id]
            if task.priority.value > pending_task.priority.value:
                self.pending_tasks.insert(i, task_id)
                inserted = True
                break
        
        if not inserted:
            self.pending_tasks.append(task_id)
    
    def get_next_task(self) -> Optional[Task]:
        """Get the next task ready for execution (no unmet dependencies)"""
        for task_id in self.pending_tasks[:]:
            task = self.tasks[task_id]
            if self._dependencies_met(task):
                self.pending_tasks.remove(task_id)
                return task
        return None
    
    def _dependencies_met(self, task: Task) -> bool:
        """Check if all task dependencies are completed"""
        for dep_id in task.dependencies:
            if dep_id not in self.completed_tasks:
                return False
        return True
    
    def mark_running(self, task_id: str, async_task: asyncio.Task) -> None:
        """Mark task as running"""
        if task_id in self.tasks:
            self.tasks[task_id].status = TaskStatus.RUNNING
            self.tasks[task_id].started_at = datetime.now()
            self.running_tasks[task_id] = async_task
    
    def mark_completed(self, task_id: str, result: Any = None) -> None:
        """Mark task as completed"""
        if task_id in self.tasks:
            self.tasks[task_id].status = TaskStatus.COMPLETED
            self.tasks[task_id].completed_at = datetime.now()
            self.tasks[task_id].result = result
            self.completed_tasks.append(task_id)
            if task_id in self.running_tasks:
                del self.running_tasks[task_id]
            self.logger.info(f"Task completed: {task_id}")
    
    def mark_failed(self, task_id: str, error: str) -> None:
        """Mark task as failed"""
        if task_id in self.tasks:
            self.tasks[task_id].status = TaskStatus.FAILED
            self.tasks[task_id].completed_at = datetime.now()
            self.tasks[task_id].error = error
            self.failed_tasks.append(task_id)
            if task_id in self.running_tasks:
                del self.running_tasks[task_id]
            self.logger.error(f"Task failed: {task_id} - {error}")
    
    def get_task_status(self, task_id: str) -> Optional[TaskStatus]:
        """Get task status"""
        task = self.tasks.get(task_id)
        return task.status if task else None
    
    def cancel_task(self, task_id: str) -> bool:
        """Cancel a pending or running task"""
        if task_id in self.pending_tasks:
            self.pending_tasks.remove(task_id)
            self.tasks[task_id].status = TaskStatus.CANCELLED
            return True
        elif task_id in self.running_tasks:
            async_task = self.running_tasks[task_id]
            async_task.cancel()
            self.tasks[task_id].status = TaskStatus.CANCELLED
            del self.running_tasks[task_id]
            return True
        return False


class AgentCoordinator:
    """Coordinates multiple agents and manages complex workflows"""
    
    def __init__(self, max_concurrent_tasks: int = 5):
        self.registry = AgentRegistry()
        self.task_queue = TaskQueue()
        self.max_concurrent_tasks = max_concurrent_tasks
        self.is_running = False
        self.logger = get_logger("agent.coordinator")
        self._executor_task: Optional[asyncio.Task] = None
    
    def register_agent(self, agent: BaseAgent, capabilities: List[AgentCapability]) -> None:
        """Register an agent with the coordinator"""
        self.registry.register_agent(agent, capabilities)
    
    async def start(self) -> None:
        """Start the coordinator task executor"""
        if not self.is_running:
            self.is_running = True
            self._executor_task = asyncio.create_task(self._execute_tasks())
            self.logger.info("Agent coordinator started")
    
    async def stop(self) -> None:
        """Stop the coordinator and cancel all tasks"""
        self.is_running = False
        if self._executor_task:
            self._executor_task.cancel()
            try:
                await self._executor_task
            except asyncio.CancelledError:
                pass
        
        # Cancel all running tasks
        for async_task in self.task_queue.running_tasks.values():
            async_task.cancel()
        
        self.logger.info("Agent coordinator stopped")
    
    async def execute_task(
        self,
        agent_name: str,
        method: str,
        *args,
        priority: TaskPriority = TaskPriority.NORMAL,
        dependencies: Optional[List[str]] = None,
        **kwargs
    ) -> str:
        """Submit a task for execution"""
        task = Task(
            name=f"{agent_name}.{method}",
            agent_name=agent_name,
            method=method,
            args=args,
            kwargs=kwargs,
            priority=priority,
            dependencies=dependencies or []
        )
        
        return self.task_queue.add_task(task)
    
    async def execute_workflow(
        self,
        workflow_steps: List[Dict[str, Any]]
    ) -> List[str]:
        """Execute a complex workflow with multiple dependent tasks"""
        task_ids = []
        
        for step in workflow_steps:
            agent_name = step.get('agent_name')
            method = step.get('method')
            args = step.get('args', [])
            kwargs = step.get('kwargs', {})
            priority = TaskPriority(step.get('priority', TaskPriority.NORMAL.value))
            dependencies = step.get('dependencies', [])
            
            # Convert dependency names to task IDs if needed
            if dependencies:
                dep_task_ids = []
                for dep in dependencies:
                    if isinstance(dep, int) and dep < len(task_ids):
                        dep_task_ids.append(task_ids[dep])
                    elif isinstance(dep, str):
                        dep_task_ids.append(dep)
                dependencies = dep_task_ids
            
            task_id = await self.execute_task(
                agent_name=agent_name,
                method=method,
                *args,
                priority=priority,
                dependencies=dependencies,
                **kwargs
            )
            task_ids.append(task_id)
        
        return task_ids
    
    async def wait_for_task(self, task_id: str, timeout: Optional[float] = None) -> Any:
        """Wait for a task to complete and return its result"""
        start_time = datetime.now()
        
        while True:
            task = self.task_queue.tasks.get(task_id)
            if not task:
                raise ValueError(f"Task {task_id} not found")
            
            if task.status == TaskStatus.COMPLETED:
                return task.result
            elif task.status == TaskStatus.FAILED:
                raise Exception(f"Task failed: {task.error}")
            elif task.status == TaskStatus.CANCELLED:
                raise Exception("Task was cancelled")
            
            if timeout and (datetime.now() - start_time).total_seconds() > timeout:
                raise asyncio.TimeoutError(f"Task {task_id} timed out")
            
            await asyncio.sleep(0.1)
    
    async def _execute_tasks(self) -> None:
        """Main task execution loop"""
        while self.is_running:
            try:
                # Check if we can start more tasks
                if len(self.task_queue.running_tasks) < self.max_concurrent_tasks:
                    task = self.task_queue.get_next_task()
                    
                    if task:
                        # Get the agent for this task
                        agent = self.registry.get_agent(task.agent_name)
                        if agent:
                            # Create and start the task
                            async_task = asyncio.create_task(
                                self._execute_single_task(task, agent)
                            )
                            self.task_queue.mark_running(task.id, async_task)
                        else:
                            self.task_queue.mark_failed(
                                task.id, 
                                f"Agent {task.agent_name} not found"
                            )
                
                await asyncio.sleep(0.1)  # Prevent busy waiting
                
            except Exception as e:
                self.logger.error(f"Error in task executor: {str(e)}")
                await asyncio.sleep(1)  # Back off on errors
    
    async def _execute_single_task(self, task: Task, agent: BaseAgent) -> None:
        """Execute a single task"""
        try:
            self.logger.info(f"Executing task {task.id}: {task.name}")
            
            # Get the method from the agent
            method = getattr(agent, task.method, None)
            if not method:
                raise AttributeError(f"Method {task.method} not found on agent {agent.name}")
            
            # Execute the method
            if asyncio.iscoroutinefunction(method):
                result = await method(*task.args, **task.kwargs)
            else:
                result = method(*task.args, **task.kwargs)
            
            # Mark task as completed
            self.task_queue.mark_completed(task.id, result)
            
            # Call callback if provided
            if task.callback:
                try:
                    if asyncio.iscoroutinefunction(task.callback):
                        await task.callback(result)
                    else:
                        task.callback(result)
                except Exception as e:
                    self.logger.error(f"Task callback failed: {str(e)}")
            
        except Exception as e:
            self.task_queue.mark_failed(task.id, str(e))
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get overall system status"""
        return {
            "is_running": self.is_running,
            "registered_agents": len(self.registry.agents),
            "pending_tasks": len(self.task_queue.pending_tasks),
            "running_tasks": len(self.task_queue.running_tasks),
            "completed_tasks": len(self.task_queue.completed_tasks),
            "failed_tasks": len(self.task_queue.failed_tasks),
            "agents": [
                {
                    "name": name,
                    "capabilities": [cap.name for cap in self.registry.get_capabilities(name)]
                }
                for name in self.registry.list_agents()
            ]
        }


# Global coordinator instance
coordinator = AgentCoordinator()