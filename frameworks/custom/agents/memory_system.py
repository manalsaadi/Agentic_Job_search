"""Agent Memory System - Manages persistent state and knowledge for agents"""

from typing import Dict, List, Any, Optional, Union, Type
from datetime import datetime, timedelta
from dataclasses import dataclass, field, asdict
from abc import ABC, abstractmethod
import json
import pickle
import hashlib
from enum import Enum
from pathlib import Path

from utils.logger import get_logger


class MemoryType(Enum):
    """Types of agent memory"""
    SHORT_TERM = "short_term"  # Session-based, volatile
    WORKING = "working"        # Current task context
    LONG_TERM = "long_term"    # Persistent across sessions
    EPISODIC = "episodic"      # Event-based memories
    SEMANTIC = "semantic"      # Knowledge and facts


@dataclass
class MemoryEntry:
    """Represents a single memory entry"""
    id: str
    content: Any
    memory_type: MemoryType
    agent_name: str
    created_at: datetime = field(default_factory=datetime.now)
    accessed_at: datetime = field(default_factory=datetime.now)
    access_count: int = 0
    importance: float = 1.0  # 0-1 scale
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    expires_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        data['accessed_at'] = self.accessed_at.isoformat()
        if self.expires_at:
            data['expires_at'] = self.expires_at.isoformat()
        data['memory_type'] = self.memory_type.value
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MemoryEntry':
        """Create from dictionary"""
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        data['accessed_at'] = datetime.fromisoformat(data['accessed_at'])
        if data.get('expires_at'):
            data['expires_at'] = datetime.fromisoformat(data['expires_at'])
        data['memory_type'] = MemoryType(data['memory_type'])
        return cls(**data)


class MemoryStore(ABC):
    """Abstract base class for memory storage backends"""
    
    @abstractmethod
    async def store(self, entry: MemoryEntry) -> None:
        """Store a memory entry"""
        pass
    
    @abstractmethod
    async def retrieve(self, entry_id: str) -> Optional[MemoryEntry]:
        """Retrieve a memory entry by ID"""
        pass
    
    @abstractmethod
    async def query(
        self,
        agent_name: Optional[str] = None,
        memory_type: Optional[MemoryType] = None,
        tags: Optional[List[str]] = None,
        limit: int = 100
    ) -> List[MemoryEntry]:
        """Query memory entries"""
        pass
    
    @abstractmethod
    async def delete(self, entry_id: str) -> bool:
        """Delete a memory entry"""
        pass
    
    @abstractmethod
    async def cleanup_expired(self) -> int:
        """Clean up expired entries, return count of deleted entries"""
        pass


class FileMemoryStore(MemoryStore):
    """File-based memory storage implementation"""
    
    def __init__(self, storage_dir: str = "data/memory"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.logger = get_logger("memory.file_store")
        self._memory_cache: Dict[str, MemoryEntry] = {}
        self._load_existing_memories()
    
    def _load_existing_memories(self) -> None:
        """Load existing memories from files"""
        for memory_file in self.storage_dir.glob("*.json"):
            try:
                with open(memory_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    entry = MemoryEntry.from_dict(data)
                    self._memory_cache[entry.id] = entry
            except Exception as e:
                self.logger.error(f"Error loading memory from {memory_file}: {str(e)}")
    
    async def store(self, entry: MemoryEntry) -> None:
        """Store a memory entry"""
        self._memory_cache[entry.id] = entry
        
        # Save to file
        file_path = self.storage_dir / f"{entry.id}.json"
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(entry.to_dict(), f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Error saving memory {entry.id}: {str(e)}")
    
    async def retrieve(self, entry_id: str) -> Optional[MemoryEntry]:
        """Retrieve a memory entry by ID"""
        entry = self._memory_cache.get(entry_id)
        if entry:
            # Update access metadata
            entry.accessed_at = datetime.now()
            entry.access_count += 1
            await self.store(entry)  # Update the stored version
        return entry
    
    async def query(
        self,
        agent_name: Optional[str] = None,
        memory_type: Optional[MemoryType] = None,
        tags: Optional[List[str]] = None,
        limit: int = 100
    ) -> List[MemoryEntry]:
        """Query memory entries"""
        results = []
        
        for entry in self._memory_cache.values():
            # Check expiration
            if entry.expires_at and datetime.now() > entry.expires_at:
                continue
            
            # Filter by criteria
            if agent_name and entry.agent_name != agent_name:
                continue
            
            if memory_type and entry.memory_type != memory_type:
                continue
            
            if tags:
                if not any(tag in entry.tags for tag in tags):
                    continue
            
            results.append(entry)
        
        # Sort by importance and recency
        results.sort(
            key=lambda x: (x.importance, x.accessed_at),
            reverse=True
        )
        
        return results[:limit]
    
    async def delete(self, entry_id: str) -> bool:
        """Delete a memory entry"""
        if entry_id in self._memory_cache:
            del self._memory_cache[entry_id]
            
            # Delete file
            file_path = self.storage_dir / f"{entry_id}.json"
            if file_path.exists():
                file_path.unlink()
            
            return True
        return False
    
    async def cleanup_expired(self) -> int:
        """Clean up expired entries"""
        now = datetime.now()
        expired_ids = []
        
        for entry_id, entry in self._memory_cache.items():
            if entry.expires_at and now > entry.expires_at:
                expired_ids.append(entry_id)
        
        for entry_id in expired_ids:
            await self.delete(entry_id)
        
        self.logger.info(f"Cleaned up {len(expired_ids)} expired memories")
        return len(expired_ids)


class AgentMemoryManager:
    """Manages memory for individual agents"""
    
    def __init__(
        self,
        agent_name: str,
        memory_store: Optional[MemoryStore] = None
    ):
        self.agent_name = agent_name
        self.memory_store = memory_store or FileMemoryStore()
        self.logger = get_logger(f"memory.{agent_name}")
        
        # Memory limits by type
        self.memory_limits = {
            MemoryType.SHORT_TERM: 50,
            MemoryType.WORKING: 20,
            MemoryType.LONG_TERM: 1000,
            MemoryType.EPISODIC: 500,
            MemoryType.SEMANTIC: 2000
        }
    
    def _generate_memory_id(self, content: Any) -> str:
        """Generate a unique ID for memory content"""
        content_str = str(content)
        hash_object = hashlib.md5(
            f"{self.agent_name}_{content_str}_{datetime.now()}".encode()
        )
        return hash_object.hexdigest()
    
    async def remember(
        self,
        content: Any,
        memory_type: MemoryType = MemoryType.SHORT_TERM,
        importance: float = 1.0,
        tags: Optional[List[str]] = None,
        expires_in: Optional[timedelta] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """Store a new memory"""
        memory_id = self._generate_memory_id(content)
        
        expires_at = None
        if expires_in:
            expires_at = datetime.now() + expires_in
        elif memory_type == MemoryType.SHORT_TERM:
            expires_at = datetime.now() + timedelta(hours=24)
        elif memory_type == MemoryType.WORKING:
            expires_at = datetime.now() + timedelta(hours=2)
        
        entry = MemoryEntry(
            id=memory_id,
            content=content,
            memory_type=memory_type,
            agent_name=self.agent_name,
            importance=importance,
            tags=tags or [],
            metadata=metadata or {},
            expires_at=expires_at
        )
        
        await self.memory_store.store(entry)
        await self._enforce_memory_limits(memory_type)
        
        self.logger.debug(f"Stored memory {memory_id} of type {memory_type.value}")
        return memory_id
    
    async def recall(
        self,
        memory_id: Optional[str] = None,
        memory_type: Optional[MemoryType] = None,
        tags: Optional[List[str]] = None,
        limit: int = 10
    ) -> Union[Optional[MemoryEntry], List[MemoryEntry]]:
        """Recall memories"""
        if memory_id:
            return await self.memory_store.retrieve(memory_id)
        else:
            return await self.memory_store.query(
                agent_name=self.agent_name,
                memory_type=memory_type,
                tags=tags,
                limit=limit
            )
    
    async def forget(self, memory_id: str) -> bool:
        """Delete a specific memory"""
        success = await self.memory_store.delete(memory_id)
        if success:
            self.logger.debug(f"Forgot memory {memory_id}")
        return success
    
    async def _enforce_memory_limits(self, memory_type: MemoryType) -> None:
        """Enforce memory limits by removing least important/oldest memories"""
        limit = self.memory_limits.get(memory_type, 100)
        
        memories = await self.memory_store.query(
            agent_name=self.agent_name,
            memory_type=memory_type,
            limit=limit * 2  # Get more than limit to check
        )
        
        if len(memories) > limit:
            # Sort by importance (ascending) and age (oldest first)
            memories.sort(
                key=lambda x: (x.importance, -x.accessed_at.timestamp())
            )
            
            # Remove excess memories
            for memory in memories[limit:]:
                await self.memory_store.delete(memory.id)
            
            self.logger.debug(
                f"Enforced memory limit for {memory_type.value}: "
                f"removed {len(memories) - limit} memories"
            )
    
    async def get_working_context(self) -> Dict[str, Any]:
        """Get current working memory as context"""
        working_memories = await self.recall(
            memory_type=MemoryType.WORKING,
            limit=20
        )
        
        if not isinstance(working_memories, list):
            working_memories = []
        
        context = {
            "current_task": None,
            "recent_interactions": [],
            "active_data": {}
        }
        
        for memory in working_memories:
            if 'task' in memory.tags:
                context['current_task'] = memory.content
            elif 'interaction' in memory.tags:
                context['recent_interactions'].append(memory.content)
            else:
                context['active_data'][memory.id] = memory.content
        
        return context
    
    async def update_working_memory(self, key: str, value: Any) -> str:
        """Update working memory with new information"""
        return await self.remember(
            content={key: value},
            memory_type=MemoryType.WORKING,
            importance=0.8,
            tags=['working_data']
        )
    
    async def start_task(self, task_description: str) -> str:
        """Mark the start of a new task in working memory"""
        # Clear previous task memories
        task_memories = await self.recall(tags=['task'])
        if isinstance(task_memories, list):
            for memory in task_memories:
                await self.forget(memory.id)
        
        return await self.remember(
            content=task_description,
            memory_type=MemoryType.WORKING,
            importance=1.0,
            tags=['task', 'current'],
            expires_in=timedelta(hours=4)
        )
    
    async def learn_fact(self, fact: str, category: str = "general") -> str:
        """Store a fact in semantic memory"""
        return await self.remember(
            content=fact,
            memory_type=MemoryType.SEMANTIC,
            importance=0.9,
            tags=['fact', category]
        )
    
    async def record_episode(
        self,
        event: str,
        outcome: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """Record an episodic memory (event + outcome)"""
        episode_data = {
            'event': event,
            'outcome': outcome,
            'timestamp': datetime.now().isoformat()
        }
        
        return await self.remember(
            content=episode_data,
            memory_type=MemoryType.EPISODIC,
            importance=0.7,
            tags=['episode', 'experience'],
            metadata=metadata
        )
    
    async def cleanup(self) -> Dict[str, int]:
        """Clean up expired memories and return statistics"""
        expired_count = await self.memory_store.cleanup_expired()
        
        # Get memory statistics
        stats = {}
        for memory_type in MemoryType:
            memories = await self.recall(memory_type=memory_type, limit=10000)
            if isinstance(memories, list):
                stats[memory_type.value] = len(memories)
            else:
                stats[memory_type.value] = 0
        
        stats['expired_cleaned'] = expired_count
        return stats
    
    async def get_memory_summary(self) -> Dict[str, Any]:
        """Get a summary of agent's memory"""
        summary = {
            'agent_name': self.agent_name,
            'memory_counts': {},
            'total_memories': 0,
            'working_context': await self.get_working_context()
        }
        
        for memory_type in MemoryType:
            memories = await self.recall(memory_type=memory_type, limit=10000)
            count = len(memories) if isinstance(memories, list) else 0
            summary['memory_counts'][memory_type.value] = count
            summary['total_memories'] += count
        
        return summary