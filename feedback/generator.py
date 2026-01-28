"""
Feedback generator
Converts technical findings into developer-friendly explanations
"""

from typing import List, Dict, Any
from dataclasses import dataclass
from feedback.templates import get_feedback_template

@dataclass
class FeedbackItem:
    """Structured feedback item"""
    id: str
    title: str
    what: str  # What is happening
    where: str  # Where it's happening
    why: str  # Why it matters
    how: str  # How to improve
    severity: str
    confidence: float
    category: str
    occurrence_count: int
    evidence: List[str]
    metadata: Dict[str, Any]

class FeedbackGenerator:
    """Generates human-readable feedback from findings"""
    
    def __init__(self, config):
        self.config = config
    
    def generate_feedback(self, findings: List[Dict[str, Any]]) -> List[FeedbackItem]:
        """
        Convert findings into structured feedback
        
        Args:
            findings: List of finding dictionaries
            
        Returns:
            List of FeedbackItem objects
        """
        feedback_items = []
        
        for finding in findings:
            feedback = self._create_feedback_item(finding)
            feedback_items.append(feedback)
        
        return feedback_items
    
    def _create_feedback_item(self, finding: Dict[str, Any]) -> FeedbackItem:
        """Create a feedback item from a finding"""
        category = finding.get('category', 'unknown')
        template = get_feedback_template(category)
        
        # Extract information
        what = self._generate_what(finding)
        where = self._generate_where(finding)
        why = self._generate_why(finding, template)
        how = self._generate_how(finding, template)
        
        return FeedbackItem(
            id=finding.get('id', ''),
            title=finding.get('title', ''),
            what=what,
            where=where,
            why=why,
            how=how,
            severity=finding.get('severity', 'low'),
            confidence=finding.get('confidence', 0.5),
            category=category,
            occurrence_count=finding.get('occurrence_count', 0),
            evidence=finding.get('evidence', []),
            metadata=finding.get('metadata', {})
        )
    
    def _generate_what(self, finding: Dict[str, Any]) -> str:
        """Generate the 'what is happening' explanation"""
        description = finding.get('description', '')
        occurrence_count = finding.get('occurrence_count', 0)
        
        return (
            f"{description} "
            f"This issue has been observed {occurrence_count} time(s)."
        )
    
    def _generate_where(self, finding: Dict[str, Any]) -> str:
        """Generate the 'where it's happening' explanation"""
        affected_files = finding.get('affected_files', [])
        affected_routes = finding.get('affected_routes', [])
        
        locations = []
        
        if affected_files:
            file_list = ', '.join(affected_files[:3])
            if len(affected_files) > 3:
                file_list += f" and {len(affected_files) - 3} more"
            locations.append(f"Files: {file_list}")
        
        if affected_routes:
            route_list = ', '.join(affected_routes[:3])
            if len(affected_routes) > 3:
                route_list += f" and {len(affected_routes) - 3} more"
            locations.append(f"Routes/Endpoints: {route_list}")
        
        if locations:
            return ' | '.join(locations)
        else:
            return "Location information not available"
    
    def _generate_why(self, finding: Dict[str, Any], template: Dict[str, str]) -> str:
        """Generate the 'why it matters' explanation"""
        severity = finding.get('severity', 'low')
        category = finding.get('category', 'unknown')
        
        # Use template
        base_why = template.get('why', '')
        
        # Add severity context
        severity_impact = {
            'critical': "This is a critical issue that requires immediate attention.",
            'high': "This is a high-priority issue that significantly impacts system quality.",
            'medium': "This issue moderately affects system quality and should be addressed.",
            'low': "While this is a lower-priority issue, addressing it will improve overall quality."
        }
        
        impact = severity_impact.get(severity, '')
        
        return f"{base_why} {impact}"
    
    def _generate_how(self, finding: Dict[str, Any], template: Dict[str, str]) -> str:
        """Generate the 'how to improve' recommendation"""
        category = finding.get('category', 'unknown')
        
        # Use template
        base_how = template.get('how', '')
        
        # Add category-specific guidance
        if category == 'error':
            base_how += " Review error logs and stack traces to identify the root cause."
        elif category == 'performance':
            base_how += " Profile the affected endpoints to identify bottlenecks."
        elif category == 'ux':
            base_how += " Consider user testing and gather feedback on the affected flows."
        
        return base_how
