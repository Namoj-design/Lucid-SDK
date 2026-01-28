"""
Performance analyzer
Detects bottlenecks and slow operations
"""

from typing import List, Dict, Any
from datetime import datetime
from collections import defaultdict
import statistics

from ingestion.schema import Finding, Severity
from ingestion.storage import DataStore
from analysis.utils import generate_finding_id
from analysis.scoring import calculate_confidence, calculate_severity

class PerformanceAnalyzer:
    """Analyzes performance metrics to detect bottlenecks"""
    
    # Thresholds (in milliseconds)
    SLOW_THRESHOLD = 1000  # 1 second
    VERY_SLOW_THRESHOLD = 3000  # 3 seconds
    
    def __init__(self, config, data_store: DataStore):
        self.config = config
        self.data_store = data_store
    
    def analyze(self) -> List[Finding]:
        """Run performance analysis"""
        findings = []
        
        # Get performance events
        perf_events = self.data_store.get_performance_events(limit=10000)
        
        if not perf_events:
            return findings
        
        # Group by endpoint/route
        by_endpoint = defaultdict(list)
        
        for event in perf_events:
            metadata = event.get('metadata', {})
            if isinstance(metadata, str):
                import json
                try:
                    metadata = json.loads(metadata)
                except:
                    metadata = {}
            
            endpoint = metadata.get('endpoint') or metadata.get('route') or 'unknown'
            duration = metadata.get('duration_ms') or metadata.get('duration')
            
            if duration:
                by_endpoint[endpoint].append({
                    'duration': float(duration),
                    'timestamp': event.get('timestamp'),
                    'metadata': metadata
                })
        
        # Analyze each endpoint
        for endpoint, requests in by_endpoint.items():
            if len(requests) < 3:  # Need at least 3 samples
                continue
            
            durations = [r['duration'] for r in requests]
            avg_duration = statistics.mean(durations)
            max_duration = max(durations)
            p95_duration = self._percentile(durations, 95)
            
            # Check if endpoint is slow
            if avg_duration > self.SLOW_THRESHOLD or p95_duration > self.VERY_SLOW_THRESHOLD:
                # Calculate severity
                impact_score = min(1.0, avg_duration / (self.VERY_SLOW_THRESHOLD * 2))
                severity = calculate_severity(
                    impact_score=impact_score,
                    frequency=len(requests),
                    affects_users=True
                )
                
                # Calculate confidence
                confidence = calculate_confidence(
                    sample_size=len(requests),
                    pattern_strength=min(1.0, avg_duration / self.SLOW_THRESHOLD),
                    data_quality=0.9
                )
                
                # Create finding
                finding = Finding(
                    id=generate_finding_id('performance', f"slow_endpoint_{endpoint}"),
                    title=f"Performance Bottleneck: {endpoint}",
                    description=self._generate_performance_description(
                        endpoint, avg_duration, max_duration, p95_duration, len(requests)
                    ),
                    severity=severity,
                    confidence=confidence,
                    category='performance',
                    affected_files=[],
                    affected_routes=[endpoint],
                    occurrence_count=len(requests),
                    first_seen=None,
                    last_seen=None,
                    evidence=[f"Sample duration: {r['duration']:.0f}ms" for r in requests[:5]],
                    metadata={
                        'endpoint': endpoint,
                        'avg_duration_ms': avg_duration,
                        'max_duration_ms': max_duration,
                        'p95_duration_ms': p95_duration,
                        'request_count': len(requests)
                    }
                )
                
                findings.append(finding)
        
        return findings
    
    def _percentile(self, data: List[float], percentile: int) -> float:
        """Calculate percentile of data"""
        if not data:
            return 0.0
        sorted_data = sorted(data)
        index = int(len(sorted_data) * (percentile / 100))
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    def _generate_performance_description(
        self, endpoint: str, avg: float, max_val: float, p95: float, count: int
    ) -> str:
        """Generate human-readable description for performance finding"""
        return (
            f"The endpoint '{endpoint}' is experiencing performance issues. "
            f"Average response time is {avg:.0f}ms (analyzed from {count} requests), "
            f"with a 95th percentile of {p95:.0f}ms and maximum of {max_val:.0f}ms. "
            f"This suggests potential bottlenecks that could impact user experience."
        )
