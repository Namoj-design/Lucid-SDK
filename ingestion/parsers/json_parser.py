"""
JSON log parser
Handles JSON and JSONL format logs
"""

import json
from datetime import datetime
from typing import List, Optional
from pathlib import Path

from ingestion.parsers.base_parser import BaseParser
from ingestion.schema import Event, EventType, Severity
from ingestion.privacy import sanitize_data

class JSONParser(BaseParser):
    """Parser for JSON/JSONL formatted logs"""
    
    def parse_file(self, file_path: str) -> List[Event]:
        """Parse a JSON or JSONL file"""
        events = []
        file_path_obj = Path(file_path)
        
        with open(file_path, 'r') as f:
            # Try to parse as JSONL (one JSON object per line)
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                
                try:
                    event = self.parse_line(line)
                    if event:
                        event.source_file = file_path_obj.name
                        event.line_number = line_num
                        events.append(event)
                except json.JSONDecodeError:
                    # If JSONL parsing fails, might be a single JSON array
                    # Try to parse the whole file
                    if line_num == 1:
                        f.seek(0)
                        try:
                            data = json.load(f)
                            if isinstance(data, list):
                                for item in data:
                                    event = self._parse_json_object(item)
                                    if event:
                                        events.append(event)
                            else:
                                event = self._parse_json_object(data)
                                if event:
                                    events.append(event)
                            break
                        except:
                            pass
        
        return events
    
    def parse_line(self, line: str) -> Optional[Event]:
        """Parse a single JSON line"""
        try:
            data = json.loads(line)
            return self._parse_json_object(data)
        except json.JSONDecodeError:
            return None
    
    def _parse_json_object(self, data: dict) -> Optional[Event]:
        """Parse a JSON object into an Event"""
        if not isinstance(data, dict):
            return None
        
        # Sanitize PII
        data = sanitize_data(data)
        
        # Extract timestamp
        timestamp = self._extract_timestamp(data)
        
        # Extract severity
        severity = self._extract_severity(data)
        
        # Extract event type
        event_type = self._extract_event_type(data)
        
        # Extract message
        message = self._extract_message(data)
        
        # Rest goes into metadata
        metadata = {k: v for k, v in data.items() 
                   if k not in ['timestamp', 'time', 'severity', 'level', 'message', 'msg', 'type']}
        
        return Event(
            timestamp=timestamp,
            event_type=event_type,
            severity=severity,
            message=message,
            metadata=metadata
        )
    
    def _extract_timestamp(self, data: dict) -> datetime:
        """Extract timestamp from various common fields"""
        timestamp_fields = ['timestamp', 'time', '@timestamp', 'datetime', 'created_at']
        
        for field in timestamp_fields:
            if field in data:
                try:
                    # Try ISO format
                    return datetime.fromisoformat(data[field].replace('Z', '+00:00'))
                except:
                    try:
                        # Try timestamp
                        return datetime.fromtimestamp(float(data[field]))
                    except:
                        pass
        
        # Default to now
        return datetime.now()
    
    def _extract_severity(self, data: dict) -> Severity:
        """Extract severity from log level field"""
        level_fields = ['severity', 'level', 'loglevel', 'log_level']
        
        for field in level_fields:
            if field in data:
                level = str(data[field]).lower()
                
                if level in ['critical', 'fatal', 'emergency']:
                    return Severity.CRITICAL
                elif level in ['error', 'err']:
                    return Severity.HIGH
                elif level in ['warning', 'warn']:
                    return Severity.MEDIUM
                elif level in ['info', 'information']:
                    return Severity.INFO
                elif level in ['debug', 'trace']:
                    return Severity.LOW
        
        # Check if error field present
        if 'error' in data or 'exception' in data:
            return Severity.HIGH
        
        return Severity.INFO
    
    def _extract_event_type(self, data: dict) -> EventType:
        """Determine event type from log data"""
        # Check explicit type field
        if 'type' in data or 'event_type' in data:
            type_value = str(data.get('type', data.get('event_type', ''))).lower()
            
            if 'error' in type_value or 'exception' in type_value:
                return EventType.ERROR
            elif 'performance' in type_value or 'metric' in type_value:
                return EventType.PERFORMANCE
            elif 'user' in type_value or 'action' in type_value:
                return EventType.USER_ACTION
        
        # Infer from other fields
        if 'error' in data or 'exception' in data or 'stack_trace' in data:
            return EventType.ERROR
        
        if 'duration' in data or 'latency' in data or 'response_time' in data:
            return EventType.PERFORMANCE
        
        if 'user_id' in data or 'action' in data:
            return EventType.USER_ACTION
        
        return EventType.LOG
    
    def _extract_message(self, data: dict) -> str:
        """Extract log message from various fields"""
        message_fields = ['message', 'msg', 'text', 'description']
        
        for field in message_fields:
            if field in data and data[field]:
                return str(data[field])
        
        # If no message field, try to construct from error
        if 'error' in data:
            return f"Error: {data['error']}"
        
        # Fallback to JSON string of relevant fields
        return json.dumps(data)[:200]
