"""
Data persistence layer using SQLite
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any

from ingestion.schema import Event, Finding, EventType, Severity

class DataStore:
    """SQLite-based data store for events and findings"""
    
    def __init__(self, config):
        """Initialize data store"""
        self.config = config
        self.db_path = Path(config.project_root) / config.data_directory / "lucid.db"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """Initialize database schema"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    message TEXT NOT NULL,
                    metadata TEXT,
                    source_file TEXT,
                    line_number INTEGER
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS findings (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    category TEXT NOT NULL,
                    affected_files TEXT,
                    affected_routes TEXT,
                    occurrence_count INTEGER DEFAULT 0,
                    first_seen TEXT,
                    last_seen TEXT,
                    evidence TEXT,
                    metadata TEXT
                )
            """)
            
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_event_type ON events(event_type)
            """)
            
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_severity ON events(severity)
            """)
            
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_timestamp ON events(timestamp)
            """)
            
            conn.commit()
    
    def store_event(self, event: Event):
        """Store an event"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO events (timestamp, event_type, severity, message, metadata, source_file, line_number)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                event.timestamp.isoformat(),
                event.event_type.value,
                event.severity.value,
                event.message,
                json.dumps(event.metadata),
                event.source_file,
                event.line_number
            ))
            conn.commit()
    
    def store_finding(self, finding: Finding):
        """Store an analysis finding"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO findings 
                (id, title, description, severity, confidence, category, 
                 affected_files, affected_routes, occurrence_count, 
                 first_seen, last_seen, evidence, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                finding.id,
                finding.title,
                finding.description,
                finding.severity.value,
                finding.confidence,
                finding.category,
                json.dumps(finding.affected_files),
                json.dumps(finding.affected_routes),
                finding.occurrence_count,
                finding.first_seen.isoformat() if finding.first_seen else None,
                finding.last_seen.isoformat() if finding.last_seen else None,
                json.dumps(finding.evidence),
                json.dumps(finding.metadata)
            ))
            conn.commit()
    
    def get_events(self, event_type: Optional[str] = None, limit: int = 1000) -> List[Dict[str, Any]]:
        """Retrieve events"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            
            if event_type:
                cursor = conn.execute(
                    "SELECT * FROM events WHERE event_type = ? ORDER BY timestamp DESC LIMIT ?",
                    (event_type, limit)
                )
            else:
                cursor = conn.execute(
                    "SELECT * FROM events ORDER BY timestamp DESC LIMIT ?",
                    (limit,)
                )
            
            return [dict(row) for row in cursor.fetchall()]
    
    def get_findings(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieve findings"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            
            if category:
                cursor = conn.execute(
                    "SELECT * FROM findings WHERE category = ? ORDER BY severity, confidence DESC",
                    (category,)
                )
            else:
                cursor = conn.execute(
                    "SELECT * FROM findings ORDER BY severity, confidence DESC"
                )
            
            findings = []
            for row in cursor.fetchall():
                finding_dict = dict(row)
                # Parse JSON fields
                finding_dict['affected_files'] = json.loads(finding_dict['affected_files'] or '[]')
                finding_dict['affected_routes'] = json.loads(finding_dict['affected_routes'] or '[]')
                finding_dict['evidence'] = json.loads(finding_dict['evidence'] or '[]')
                finding_dict['metadata'] = json.loads(finding_dict['metadata'] or '{}')
                findings.append(finding_dict)
            
            return findings
    
    def get_event_count(self) -> int:
        """Get total event count"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM events")
            return cursor.fetchone()[0]
    
    def get_error_events(self, limit: int = 1000) -> List[Dict[str, Any]]:
        """Get error events specifically"""
        return self.get_events(event_type='error', limit=limit)
    
    def get_performance_events(self, limit: int = 1000) -> List[Dict[str, Any]]:
        """Get performance events specifically"""
        return self.get_events(event_type='performance', limit=limit)
    
    def clear_findings(self):
        """Clear all findings (useful for re-analysis)"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM findings")
            conn.commit()
