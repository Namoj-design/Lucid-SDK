"""
Confidence and severity scoring system
"""

from typing import Dict, Any
from ingestion.schema import Severity

def calculate_confidence(
    sample_size: int,
    pattern_strength: float = 1.0,
    data_quality: float = 1.0
) -> float:
    """
    Calculate confidence score for a finding
    
    Args:
        sample_size: Number of data points supporting the finding
        pattern_strength: Strength of the pattern (0-1)
        data_quality: Quality of the data (0-1)
        
    Returns:
        Confidence score between 0 and 1
    """
    # Base confidence from sample size
    if sample_size >= 100:
        size_confidence = 1.0
    elif sample_size >= 50:
        size_confidence = 0.9
    elif sample_size >= 20:
        size_confidence = 0.8
    elif sample_size >= 10:
        size_confidence = 0.7
    elif sample_size >= 5:
        size_confidence = 0.6
    else:
        size_confidence = 0.4
    
    # Combine factors
    confidence = (size_confidence * 0.5 + pattern_strength * 0.3 + data_quality * 0.2)
    
    return min(1.0, max(0.0, confidence))


def calculate_severity(
    impact_score: float,
    frequency: int,
    affects_users: bool = False
) -> Severity:
    """
    Calculate severity level for a finding
    
    Args:
        impact_score: Impact score 0-1 (how bad is it)
        frequency: How often it occurs
        affects_users: Whether it directly affects end users
        
    Returns:
        Severity enum value
    """
    # Calculate composite score
    if frequency >= 100:
        freq_multiplier = 1.5
    elif frequency >= 50:
        freq_multiplier = 1.3
    elif frequency >= 10:
        freq_multiplier = 1.1
    else:
        freq_multiplier = 1.0
    
    user_multiplier = 1.2 if affects_users else 1.0
    
    composite = impact_score * freq_multiplier * user_multiplier
    
    # Map to severity
    if composite >= 1.2:
        return Severity.CRITICAL
    elif composite >= 0.8:
        return Severity.HIGH
    elif composite >= 0.4:
        return Severity.MEDIUM
    else:
        return Severity.LOW


def rank_findings(findings: list) -> list:
    """
    Rank findings by priority (severity + confidence)
    
    Args:
        findings: List of Finding objects
        
    Returns:
        Sorted list of findings (highest priority first)
    """
    severity_order = {
        'critical': 4,
        'high': 3,
        'medium': 2,
        'low': 1,
        'info': 0
    }
    
    def priority_score(finding):
        sev_score = severity_order.get(finding.get('severity', 'low'), 0)
        conf_score = finding.get('confidence', 0.5)
        return sev_score * 10 + conf_score
    
    return sorted(findings, key=priority_score, reverse=True)
