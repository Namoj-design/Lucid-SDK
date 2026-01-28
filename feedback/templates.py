"""
Feedback templates for different finding categories
"""

from typing import Dict

def get_feedback_template(category: str) -> Dict[str, str]:
    """
    Get feedback template for a category
    
    Args:
        category: Finding category ('error', 'performance', 'ux', 'code')
        
    Returns:
        Template dictionary with why/how keys
    """
    templates = {
        'error': {
            'why': (
                "Recurring errors directly impact system reliability and user trust. "
                "Unhandled errors can cause data loss, security vulnerabilities, and poor user experience."
            ),
            'how': (
                "1. Identify the root cause by analyzing error patterns and stack traces. "
                "2. Implement proper error handling and validation. "
                "3. Add tests to prevent regression. "
                "4. Monitor error rates after deployment."
            )
        },
        'performance': {
            'why': (
                "Slow response times frustrate users and can lead to abandonment. "
                "Performance directly correlates with user satisfaction and conversion rates."
            ),
            'how': (
                "1. Profile the slow operations to identify bottlenecks. "
                "2. Consider optimizing database queries, adding caching, or improving algorithms. "
                "3. Load test the changes to verify improvements. "
                "4. Set up performance monitoring to detect future regressions."
            )
        },
        'ux': {
            'why': (
                "User experience friction points reduce engagement and satisfaction. "
                "High error rates in specific areas suggest confusing UI or broken workflows."
            ),
            'how': (
                "1. Investigate why errors concentrate in this location. "
                "2. Improve error messages and user guidance. "
                "3. Consider redesigning the flow to reduce complexity. "
                "4. Test with real users to validate improvements."
            )
        },
        'code': {
            'why': (
                "Code quality issues increase maintenance costs and bug likelihood. "
                "Complex or redundant code is harder to understand, modify, and test."
            ),
            'how': (
                "1. Refactor complex functions into smaller, testable units. "
                "2. Remove unused code and reduce duplication. "
                "3. Add documentation for complex logic. "
                "4. Improve test coverage for error-prone areas."
            )
        }
    }
    
    return templates.get(category, {
        'why': "This finding may indicate an issue worth investigating.",
        'how': "Review the affected areas and consider improvements based on the evidence."
    })
