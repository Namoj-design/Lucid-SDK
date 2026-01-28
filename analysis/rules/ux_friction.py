"""
UX friction analyzer
Detects user experience issues and abandonment patterns
"""

from typing import List, Dict, Any
from datetime import datetime
from collections import defaultdict, Counter

from ingestion.schema import Finding, Severity
from ingestion.storage import DataStore
from analysis.utils import generate_finding_id
from analysis.scoring import calculate_confidence, calculate_severity

class UXFrictionAnalyzer:
    """Analyzes user behavior patterns to detect UX friction points"""
    
    def __init__(self, config, data_store: DataStore):
        self.config = config
        self.data_store = data_store
    
    def analyze(self) -> List[Finding]:
        """Run UX friction analysis"""
        findings = []
        
        # Get all events (errors and user actions)
        all_events = self.data_store.get_events(limit=10000)
        
        if not all_events:
            return findings
        
        # Analyze error frequency by screen/route
        error_hotspots = self._find_error_hotspots(all_events)
        
        for location, error_info in error_hotspots.items():
            if error_info['count'] < 5:  # Skip low-frequency issues
                continue
            
            # Calculate severity
            severity = calculate_severity(
                impact_score=0.7,  # UX friction moderately impacts users
                frequency=error_info['count'],
                affects_users=True
            )
            
            # Calculate confidence
            confidence = calculate_confidence(
                sample_size=error_info['count'],
                pattern_strength=0.8,
                data_quality=0.8
            )
            
            finding = Finding(
                id=generate_finding_id('ux', f"error_hotspot_{location}"),
                title=f"UX Friction Point: {location}",
                description=self._generate_ux_description(location, error_info),
                severity=severity,
                confidence=confidence,
                category='ux',
                affected_files=[],
                affected_routes=[location],
                occurrence_count=error_info['count'],
                first_seen=None,
                last_seen=None,
                evidence=error_info['sample_errors'][:5],
                metadata={
                    'location': location,
                    'error_count': error_info['count'],
                    'unique_errors': error_info['unique_count']
                }
            )
            
            findings.append(finding)
        
        return findings
    
    def _find_error_hotspots(self, events: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
        """
        Find locations (screens/routes) with high error concentration
        
        Returns:
            Dictionary mapping location to error information
        """
        hotspots = defaultdict(lambda: {
            'count': 0,
            'errors': [],
            'sample_errors': []
        })
        
        for event in events:
            if event.get('event_type') == 'error' or event.get('severity') in ['high', 'critical']:
                # Extract location from metadata
                metadata = event.get('metadata', {})
                if isinstance(metadata, str):
                    import json
                    try:
                        metadata = json.loads(metadata)
                    except:
                        metadata = {}
                
                location = (
                    metadata.get('screen') or 
                    metadata.get('route') or 
                    metadata.get('path') or 
                    event.get('source_file') or
                    'unknown'
                )
                
                hotspots[location]['count'] += 1
                hotspots[location]['errors'].append(event.get('message', ''))
                if len(hotspots[location]['sample_errors']) < 5:
                    hotspots[location]['sample_errors'].append(event.get('message', '')[:100])
        
        # Add unique error count
        for location, info in hotspots.items():
            info['unique_count'] = len(set(info['errors']))
        
        # Filter out locations with too few errors
        return {loc: info for loc, info in hotspots.items() if info['count'] >= 5}
    
    def _generate_ux_description(self, location: str, error_info: Dict[str, Any]) -> str:
        """Generate human-readable description for UX finding"""
        return (
            f"The location '{location}' has a high concentration of errors "
            f"({error_info['count']} occurrences across {error_info['unique_count']} unique error types). "
            f"This suggests a significant friction point that may be frustrating users or blocking workflows. "
            f"Investigating and fixing these errors could substantially improve user experience."
        )
