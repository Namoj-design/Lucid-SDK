"""
Utility functions for analysis
"""

import hashlib

def generate_finding_id(category: str, title: str) -> str:
    """Generate a unique finding ID"""
    content = f"{category}:{title}"
    return hashlib.md5(content.encode()).hexdigest()[:16]
