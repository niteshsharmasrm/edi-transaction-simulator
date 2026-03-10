"""Convert EDI documents to JSON format."""

import json
from typing import Dict, Any
from src.parser.x12_parser import X12Parser
from src.parser.edifact_parser import EDIFACTParser


class EDIToJSON:
    """Convert EDI documents to JSON."""
    
    def __init__(self):
        """Initialize transformer."""
        self.x12_parser = X12Parser()
        self.edifact_parser = EDIFACTParser()
    
    def convert(self, edi_content: str) -> str:
        """Convert EDI content to JSON.
        
        Args:
            edi_content: Raw EDI document
        
        Returns:
            JSON formatted string
        """
        # Determine format
        if edi_content.strip().startswith("ISA"):
            parsed = self.x12_parser.parse(edi_content)
        elif edi_content.strip().startswith("UNB"):
            parsed = self.edifact_parser.parse(edi_content)
        else:
            parsed = {"error": "Unknown EDI format"}
        
        return json.dumps(parsed, indent=2, ensure_ascii=False)
    
    def convert_dict(self, edi_content: str) -> Dict[str, Any]:
        """Convert EDI content to dictionary."""
        if edi_content.strip().startswith("ISA"):
            return self.x12_parser.parse(edi_content)
        elif edi_content.strip().startswith("UNB"):
            return self.edifact_parser.parse(edi_content)
        else:
            return {"error": "Unknown EDI format"}
