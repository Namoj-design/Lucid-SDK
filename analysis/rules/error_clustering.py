"""
Error clustering analyzer
Groups similar errors and detects patterns
"""

from typing import List, Dict, Any
from datetime import datetime
from collections import defaultdict
import re

from ingestion.schema import Finding, Severity
from ingestion.storage import DataStore
from analysis.utils import generate_finding_id
from analysis.scoring import calculate_confidence, calculate_severity

class ErrorClusteringAnalyzer:
    """Analyzes error patterns and clusters similar errors"""
    
    def __init__(self, config, data_store: DataStore):
        self.config = config
        self.data_store = data_store
    
    def analyze(self) -> List[Finding]:
        """Run error clustering analysis"""
        findings = []
        
        # Get all error events
        error_events = self.data_store.get_error_events(limit=10000)
        
        if not error_events:
            return findings
        
        # Cluster errors by similarity
        clusters = self._cluster_errors(error_events)
        
        # Generate findings for each significant cluster
        for error_pattern, occurrences in clusters.items():
            if len(occurrences) < 2:  # Skip single occurrences
                continue
            
            # Calculate metrics
            occurrence_count = len(occurrences)
            timestamps = [e.get('timestamp') for e in occurrences if e.get('timestamp')]
            
            first_seen = min(timestamps) if timestamps else None
            last_seen = max(timestamps) if timestamps else None
            
            # Extract affected files
            affected_files = list(set([
                e.get('source_file') for e in occurrences 
                if e.get('source_file')
            ]))
            
            # Determine severity
            severity = calculate_severity(
                impact_score=0.8,  # Errors are generally high impact
                frequency=occurrence_count,
                affects_users=True
            )
            
            # Calculate confidence
            confidence = calculate_confidence(
                sample_size=occurrence_count,
                pattern_strength=0.9,  # High pattern strength for clustered errors
                data_quality=0.9
            )
            
            # Create finding
            finding = Finding(
                id=generate_finding_id('error', error_pattern),
                title=f"Recurring Error: {error_pattern}",
                description=self._generate_error_description(error_pattern, occurrence_count, affected_files),
                severity=severity,
                confidence=confidence,
                category='error',
                affected_files=affected_files,
                affected_routes=[],
                occurrence_count=occurrence_count,
                first_seen=datetime.fromisoformat(first_seen) if first_seen else None,
                last_seen=datetime.fromisoformat(last_seen) if last_seen else None,
                evidence=[e.get('message', '')[:200] for e in occurrences[:5]],  # Keep first 5 as evidence
                metadata={
                    'error_pattern': error_pattern,
                    'sample_messages': [e.get('message', '')[:100] for e in occurrences[:3]]
                }
            )
            
            findings.append(finding)
        
        return findings
    
    def _cluster_errors(self, error_events: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Cluster errors by extracting common patterns
        
        Returns:
            Dictionary mapping error pattern to list of occurrences
        """
        clusters = defaultdict(list)
        
        for event in error_events:
            message = event.get('message', '')
            
            # Extract error pattern (remove variable parts)
            pattern = self._extract_error_pattern(message)
            
            clusters[pattern].append(event)
        
        return dict(clusters)
    
    def _extract_error_pattern(self, message: str) -> str:
        """
        Extract error pattern by removing variable parts
        
        Examples:
            "Error: File not found: /path/to/file.txt" -> "Error: File not found"
            "TypeError: Cannot read property 'x' of undefined" -> "TypeError: Cannot read property of undefined"
        """
        # Remove file paths
        pattern = re.sub(r'/[\w/\.-]+', '[PATH]', message)
        
        # Remove numbers
        pattern = re.sub(r'\b\d+\b', '[NUM]', pattern)
        
        # Remove UUIDs and IDs
        pattern = re.sub(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', '[UUID]', pattern)
        pattern = re.sub(r'\b[0-9a-f]{16,}\b', '[ID]', pattern)
        
        # Remove quoted strings
        pattern = re.sub(r"'[^']*'", "'[STR]'", pattern)
        pattern = re.sub(r'"[^"]*"', '"[STR]"', pattern)
        
        # Take first 100 characters of pattern
        pattern = pattern[:100]
        
        return pattern.strip()
    
    def _generate_error_description(self, pattern: str, count: int, files: List[str]) -> str:
        """Generate human-readable description for error finding"""
        file_info = f" across {len(files)} file(s)" if files else ""
        
        return (
            f"This error pattern has occurred {count} times{file_info}. "
            f"The error appears to be systematic and suggests a recurring issue "
            f"that needs investigation and fixing."
        )
