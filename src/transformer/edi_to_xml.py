"""Convert EDI documents to XML format."""

from xml.etree.ElementTree import Element, SubElement, tostring
from typing import Dict, Any
from src.parser.x12_parser import X12Parser
from src.parser.edifact_parser import EDIFACTParser


class EDIToXML:
    """Convert EDI documents to XML."""
    
    def __init__(self):
        """Initialize transformer."""
        self.x12_parser = X12Parser()
        self.edifact_parser = EDIFACTParser()
    
    def convert(self, edi_content: str) -> str:
        """Convert EDI content to XML.
        
        Args:
            edi_content: Raw EDI document
        
        Returns:
            XML formatted string
        """
        if edi_content.strip().startswith("ISA"):
            parsed = self.x12_parser.parse(edi_content)
            xml_elem = self._dict_to_xml_x12("EDI", parsed)
        elif edi_content.strip().startswith("UNB"):
            parsed = self.edifact_parser.parse(edi_content)
            xml_elem = self._dict_to_xml_edifact("EDI", parsed)
        else:
            xml_elem = Element("EDI")
            error = SubElement(xml_elem, "error")
            error.text = "Unknown EDI format"
        
        return tostring(xml_elem, encoding='unicode', method='xml')
    
    def _dict_to_xml_x12(self, name: str, data: Dict[str, Any]) -> Element:
        """Convert X12 parsed data to XML."""
        root = Element(name)
        
        for key, value in data.items():
            if isinstance(value, dict):
                child = SubElement(root, key)
                for sub_key, sub_value in value.items():
                    sub_elem = SubElement(child, sub_key)
                    sub_elem.text = str(sub_value) if sub_value is not None else ""
            elif isinstance(value, list):
                for i, item in enumerate(value):
                    if isinstance(item, dict):
                        item_elem = SubElement(root, f"{key}_item")
                        for item_key, item_value in item.items():
                            item_sub = SubElement(item_elem, item_key)
                            item_sub.text = str(item_value) if item_value is not None else ""
            else:
                child = SubElement(root, key)
                child.text = str(value) if value is not None else ""
        
        return root
    
    def _dict_to_xml_edifact(self, name: str, data: Dict[str, Any]) -> Element:
        """Convert EDIFACT parsed data to XML."""
        return self._dict_to_xml_x12(name, data)
