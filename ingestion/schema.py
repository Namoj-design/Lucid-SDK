"""
Universal data schema for Lucid SDK
All ingested data is normalized to these schemas
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any, List
from enum import Enum

class EventType(Enum):
    """Event types"""
    LOG = "log"
    ERROR = "error"
    PERFORMANCE = "performance"
    USER_ACTION = "user_action"
    SYSTEM = "system"
    UNKNOWN = "unknown"

class Severity(Enum):
    """Severity levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"

@dataclass
class Event:
    """Base event schema"""
    timestamp: datetime
    event_type: EventType
    severity: Severity
    message: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    source_file: Optional[str] = None
    line_number: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'timestamp': self.timestamp.isoformat(),
            'event_type': self.event_type.value,
            'severity': self.severity.value,
            'message': self.message,
            'metadata': self.metadata,
            'source_file': self.source_file,
            'line_number': self.line_number
        }

@dataclass
class ErrorEvent(Event):
    """Error-specific schema"""
    error_type: Optional[str] = None
    stack_trace: Optional[List[str]] = None
    exception_class: Optional[str] = None
    error_code: Optional[str] = None
    
    def __post_init__(self):
        self.event_type = EventType.ERROR

@dataclass
class PerformanceEvent(Event):
    """Performance metrics schema"""
    duration_ms: Optional[float] = None
    endpoint: Optional[str] = None
    route: Optional[str] = None
    method: Optional[str] = None
    status_code: Optional[int] = None
    resource_usage: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        self.event_type = EventType.PERFORMANCE

@dataclass
class UserActionEvent(Event):
    """User interaction schema"""
    action: str = ""
    screen: Optional[str] = None
    user_id: Optional[str] = None  # Should be anonymized
    session_id: Optional[str] = None
    properties: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        self.event_type = EventType.USER_ACTION

@dataclass
class Finding:
    """Analysis finding/insight schema"""
    id: str
    title: str
    description: str
    severity: Severity
    confidence: float  # 0.0 to 1.0
    category: str  # 'error', 'performance', 'ux', 'code'
    affected_files: List[str] = field(default_factory=list)
    affected_routes: List[str] = field(default_factory=list)
    occurrence_count: int = 0
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None
    evidence: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'severity': self.severity.value,
            'confidence': self.confidence,
            'category': self.category,
            'affected_files': self.affected_files,
            'affected_routes': self.affected_routes,
            'occurrence_count': self.occurrence_count,
            'first_seen': self.first_seen.isoformat() if self.first_seen else None,
            'last_seen': self.last_seen.isoformat() if self.last_seen else None,
            'evidence': self.evidence,
            'metadata': self.metadata
        }
