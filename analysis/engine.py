"""
Core analysis engine
Orchestrates all analysis rules and aggregates findings
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
import hashlib

from ingestion.storage import DataStore
from ingestion.schema import Finding, Severity
from analysis.rules.error_clustering import ErrorClusteringAnalyzer
from analysis.rules.performance_analyzer import PerformanceAnalyzer
from analysis.rules.ux_friction import UXFrictionAnalyzer
from analysis.scoring import calculate_confidence, calculate_severity

class AnalysisEngine:
    """Main analysis engine that runs all rules and generates findings"""
    
    def __init__(self, config, data_store: DataStore, use_ai: bool = False):
        """
        Initialize analysis engine
        
        Args:
            config: Lucid configuration
            data_store: Data store instance
            use_ai: Whether to use AI for enhanced recommendations
        """
        self.config = config
        self.data_store = data_store
        self.use_ai = use_ai
        self.findings: List[Finding] = []
        
        # Initialize analyzers
        self.analyzers = {
            'error': ErrorClusteringAnalyzer(config, data_store),
            'performance': PerformanceAnalyzer(config, data_store),
            'ux': UXFrictionAnalyzer(config, data_store),
            # 'code': CodeAnalyzer(config, data_store),  # TODO: Implement
        }
    
    def run_all(self):
        """Run all analyzers"""
        # Clear previous findings
        self.data_store.clear_findings()
        self.findings = []
        
        for name, analyzer in self.analyzers.items():
            findings = analyzer.analyze()
            self.findings.extend(findings)
            
            # Store findings
            for finding in findings:
                self.data_store.store_finding(finding)
    
    def run_rule(self, rule_name: str):
        """
        Run a specific analyzer
        
        Args:
            rule_name: Name of the rule to run ('error', 'performance', 'ux', 'code')
        """
        if rule_name not in self.analyzers:
            raise ValueError(f"Unknown rule: {rule_name}. Available: {list(self.analyzers.keys())}")
        
        analyzer = self.analyzers[rule_name]
        findings = analyzer.analyze()
        
        # Store findings
        for finding in findings:
            self.data_store.store_finding(finding)
            if finding not in self.findings:
                self.findings.append(finding)
    
    def get_findings(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get analysis findings
        
        Args:
            category: Optional category filter
            
        Returns:
            List of findings as dictionaries
        """
        return self.data_store.get_findings(category=category)
    
    def get_summary(self) -> Dict[str, Any]:
        """Get analysis summary statistics"""
        findings = self.get_findings()
        
        return {
            'total_findings': len(findings),
            'by_severity': {
                'critical': sum(1 for f in findings if f['severity'] == 'critical'),
                'high': sum(1 for f in findings if f['severity'] == 'high'),
                'medium': sum(1 for f in findings if f['severity'] == 'medium'),
                'low': sum(1 for f in findings if f['severity'] == 'low'),
            },
            'by_category': {
                'error': sum(1 for f in findings if f['category'] == 'error'),
                'performance': sum(1 for f in findings if f['category'] == 'performance'),
                'ux': sum(1 for f in findings if f['category'] == 'ux'),
                'code': sum(1 for f in findings if f['category'] == 'code'),
            },
            'avg_confidence': sum(f['confidence'] for f in findings) / len(findings) if findings else 0
        }


# Import after class definition to avoid circular issues
from analysis.scoring import rank_findings
