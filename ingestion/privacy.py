"""
PII detection and removal
Automatically redacts sensitive information
"""

import re
from typing import Any, Dict

# Regex patterns for PII
EMAIL_PATTERN = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
IP_V4_PATTERN = r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b'
IP_V6_PATTERN = r'\b(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}\b'
PHONE_PATTERN = r'\b(?:\+?1[-.]?)?\(?\d{3}\)?[-.]?\d{3}[-.]?\d{4}\b'
SSN_PATTERN = r'\b\d{3}-\d{2}-\d{4}\b'
CREDIT_CARD_PATTERN = r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b'
API_KEY_PATTERN = r'\b[A-Za-z0-9]{32,}\b'  # Generic long alphanumeric strings

# Common sensitive field names
SENSITIVE_FIELDS = {
    'password', 'passwd', 'pwd', 'secret', 'token', 'api_key', 'apikey',
    'auth', 'authorization', 'credentials', 'credit_card', 'ssn', 'social_security'
}


def sanitize_text(text: str) -> str:
    """
    Sanitize text by removing PII
    
    Args:
        text: Text to sanitize
        
    Returns:
        Sanitized text with PII redacted
    """
    # Replace emails
    text = re.sub(EMAIL_PATTERN, '[EMAIL_REDACTED]', text)
    
    # Replace IP addresses
    text = re.sub(IP_V4_PATTERN, '[IP_REDACTED]', text)
    text = re.sub(IP_V6_PATTERN, '[IP_REDACTED]', text)
    
    # Replace phone numbers
    text = re.sub(PHONE_PATTERN, '[PHONE_REDACTED]', text)
    
    # Replace SSN
    text = re.sub(SSN_PATTERN, '[SSN_REDACTED]', text)
    
    # Replace credit cards
    text = re.sub(CREDIT_CARD_PATTERN, '[CC_REDACTED]', text)
    
    return text


def sanitize_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Sanitize dictionary data by removing PII
    
    Args:
        data: Dictionary to sanitize
        
    Returns:
        Sanitized dictionary
    """
    sanitized = {}
    
    for key, value in data.items():
        # Check if key is sensitive
        if key.lower() in SENSITIVE_FIELDS:
            sanitized[key] = '[REDACTED]'
            continue
        
        # Recursively sanitize nested dicts
        if isinstance(value, dict):
            sanitized[key] = sanitize_data(value)
        # Sanitize strings
        elif isinstance(value, str):
            sanitized[key] = sanitize_text(value)
        # Keep other types as-is
        else:
            sanitized[key] = value
    
    return sanitized


def anonymize_user_id(user_id: str) -> str:
    """
    Anonymize user ID using hash
    
    Args:
        user_id: Original user ID
        
    Returns:
        Anonymized user ID
    """
    import hashlib
    return hashlib.sha256(user_id.encode()).hexdigest()[:16]
