"""
Plaintext log parser
Handles unstructured text logs
"""

import re
from datetime import datetime
from typing import List, Optional
from pathlib import Path

from ingestion.parsers.base_parser import BaseParser
from ingestion.schema import Event, EventType, Severity
from ingestion.privacy import sanitize_text

class PlaintextParser(BaseParser):
    """Parser for plaintext/unstructured logs"""
    
    # Common log patterns
    TIMESTAMP_PATTERNS = [
        r'(\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})?)',  # ISO format
        r'(\d{2}/\d{2}/\d{4} \d{2}:\d{2}:\d{2})',  # US format
        r'(\w{3} \d{1,2} \d{2}:\d{2}:\d{2})',  # Syslog format
    ]
    
    SEVERITY_PATTERNS = r'\b(CRITICAL|FATAL|ERROR|WARN(?:ING)?|INFO|DEBUG|TRACE)\b'
    
    def parse_file(self, file_path: str) -> List[Event]:
        """Parse a plaintext log file"""
        events = []
        file_path_obj = Path(file_path)
        
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                
                event = self.parse_line(line)
                if event:
                    event.source_file = file_path_obj.name
                    event.line_number = line_num
                    events.append(event)
        
        return events
    
    def parse_line(self, line: str) -> Optional[Event]:
        """Parse a single log line"""
        # Sanitize PII
        line = sanitize_text(line)
        
        # Extract timestamp
        timestamp = self._extract_timestamp(line)
        
        # Extract severity
        severity = self._extract_severity(line)
        
        # Determine event type
        event_type = self._determine_event_type(line)
        
        # Message is the line itself
        message = line
        
        return Event(
            timestamp=timestamp,
            event_type=event_type,
            severity=severity,
            message=message,
            metadata={}
        )
    
    def _extract_timestamp(self, line: str) -> datetime:
        """Extract timestamp from log line"""
        for pattern in self.TIMESTAMP_PATTERNS:
            match = re.search(pattern, line)
            if match:
                timestamp_str = match.group(1)
                try:
                    # Try various datetime formats
                    formats = [
                        '%Y-%m-%d %H:%M:%S',
                        '%Y-%m-%dT%H:%M:%S',
                        '%Y-%m-%dT%H:%M:%S.%f',
                        '%Y-%m-%dT%H:%M:%S.%fZ',
                        '%m/%d/%Y %H:%M:%S',
                        '%b %d %H:%M:%S',
                    ]
                    
                    for fmt in formats:
                        try:
                            return datetime.strptime(timestamp_str[:len(fmt)], fmt)
                        except ValueError:
                            continue
                except:
                    pass
        
        # Default to now
        return datetime.now()
    
    def _extract_severity(self, line: str) -> Severity:
        """Extract severity from log line"""
        match = re.search(self.SEVERITY_PATTERNS, line, re.IGNORECASE)
        if match:
            level = match.group(1).upper()
            
            if level in ['CRITICAL', 'FATAL']:
                return Severity.CRITICAL
            elif level == 'ERROR':
                return Severity.HIGH
            elif level in ['WARN', 'WARNING']:
                return Severity.MEDIUM
            elif level == 'INFO':
                return Severity.INFO
            elif level in ['DEBUG', 'TRACE']:
                return Severity.LOW
        
        # Check for error indicators
        error_keywords = ['error', 'exception', 'failed', 'failure', 'crash']
        line_lower = line.lower()
        
        for keyword in error_keywords:
            if keyword in line_lower:
                return Severity.HIGH
        
        return Severity.INFO
    
    def _determine_event_type(self, line: str) -> EventType:
        """Determine event type from log line"""
        line_lower = line.lower()
        
        # Check for error indicators
        if any(word in line_lower for word in ['error', 'exception', 'traceback', 'stack trace']):
            return EventType.ERROR
        
        # Check for performance indicators
        if any(word in line_lower for word in ['duration', 'latency', 'ms', 'response time', 'took']):
            return EventType.PERFORMANCE
        
        # Check for user action indicators
        if any(word in line_lower for word in ['user', 'click', 'action', 'event']):
            return EventType.USER_ACTION
        
        return EventType.LOG
