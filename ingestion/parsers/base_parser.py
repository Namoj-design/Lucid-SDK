"""
Base parser interface
All parsers implement this interface
"""

from abc import ABC, abstractmethod
from typing import List
from ingestion.schema import Event

class BaseParser(ABC):
    """Abstract base class for all parsers"""
    
    @abstractmethod
    def parse_file(self, file_path: str) -> List[Event]:
        """
        Parse a file and return list of events
        
        Args:
            file_path: Path to the file to parse
            
        Returns:
            List of Event objects
        """
        pass
    
    @abstractmethod
    def parse_line(self, line: str) -> Event:
        """
        Parse a single line
        
        Args:
            line: Line to parse
            
        Returns:
            Event object or None if line couldn't be parsed
        """
        pass
