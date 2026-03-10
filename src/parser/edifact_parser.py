"""UN/EDIFACT EDI document parser."""

from typing import Dict, List, Any, Optional


class EDIFACTParser:
    """Parser for UN/EDIFACT EDI documents."""
    
    SEGMENT_TERMINATOR = "'"
    DATA_ELEMENT_SEPARATOR = "+"
    COMPONENT_SEPARATOR = ":"
    
    def __init__(self):
        """Initialize EDIFACT parser."""
        self.segments = []
    
    def parse(self, edi_content: str) -> Dict[str, Any]:
        """Parse an EDIFACT document into a dictionary.
        
        Args:
            edi_content: Raw EDIFACT EDI document string
        
        Returns:
            Dictionary containing parsed document data
        """
        self.segments = self._extract_segments(edi_content)
        
        result = {
            "message_type": None,
            "standard": "UN/EDIFACT",
            "interchange": {},
            "message": {},
            "business_data": {},
            "line_items": [],
            "totals": {}
        }
        
        for segment in self.segments:
            if segment.startswith("UNB"):
                result["interchange"] = self._parse_unb(segment)
            elif segment.startswith("UNH"):
                unh_data = self._parse_unh(segment)
                result["message_type"] = unh_data.get("message_type")
                result["message"] = unh_data
            elif segment.startswith("BGM"):
                result["business_data"]["beginning"] = self._parse_bgm(segment)
            elif segment.startswith("DTM"):
                self._parse_dtm(segment, result)
            elif segment.startswith("NAD"):
                self._parse_nad(segment, result)
            elif segment.startswith("LIN"):
                current_line = self._parse_lin(segment)
                result["line_items"].append(current_line)
            elif segment.startswith("QTY"):
                if result["line_items"]:
                    result["line_items"][-1].update(self._parse_qty(segment))
            elif segment.startswith("PRI"):
                if result["line_items"]:
                    result["line_items"][-1].update(self._parse_pri(segment))
            elif segment.startswith("IMD"):
                if result["line_items"]:
                    result["line_items"][-1].update(self._parse_imd(segment))
            elif segment.startswith("MOA"):
                result["totals"].update(self._parse_moa(segment))
            elif segment.startswith("UNT"):
                result["totals"]["segment_count"] = self._parse_unt(segment)
        
        return result
    
    def _extract_segments(self, edi_content: str) -> List[str]:
        """Extract individual segments from EDIFACT content."""
        segments = edi_content.split(self.SEGMENT_TERMINATOR)
        return [seg for seg in segments if seg.strip()]
    
    def _parse_unb(self, segment: str) -> Dict[str, str]:
        """Parse UNB (Interchange Control Header) segment."""
        parts = segment.split(self.DATA_ELEMENT_SEPARATOR)
        
        if len(parts) < 4:
            return {}
        
        sender_parts = parts[2].split(self.COMPONENT_SEPARATOR) if len(parts) > 2 else []
        receiver_parts = parts[3].split(self.COMPONENT_SEPARATOR) if len(parts) > 3 else []
        
        return {
            "sender_id": sender_parts[0] if sender_parts else "",
            "receiver_id": receiver_parts[0] if receiver_parts else "",
            "syntax_id": parts[1] if len(parts) > 1 else "",
            "date_time": parts[4] if len(parts) > 4 else ""
        }
    
    def _parse_unh(self, segment: str) -> Dict[str, str]:
        """Parse UNH (Message Header) segment."""
        parts = segment.split(self.DATA_ELEMENT_SEPARATOR)
        
        if len(parts) < 3:
            return {}
        
        message_type_parts = parts[2].split(self.COMPONENT_SEPARATOR) if len(parts) > 2 else []
        
        return {
            "message_reference_number": parts[1] if len(parts) > 1 else "",
            "message_type": message_type_parts[0] if message_type_parts else "",
            "message_version": message_type_parts[1] if len(message_type_parts) > 1 else ""
        }
    
    def _parse_bgm(self, segment: str) -> Dict[str, str]:
        """Parse BGM (Beginning of Message) segment."""
        parts = segment.split(self.DATA_ELEMENT_SEPARATOR)
        
        if len(parts) < 3:
            return {}
        
        return {
            "message_function_code": parts[1],
            "document_number": parts[2],
            "document_date": parts[3] if len(parts) > 3 else ""
        }
    
    def _parse_dtm(self, segment: str, result: Dict) -> None:
        """Parse DTM (Date/Time/Period) segment."""
        parts = segment.split(self.DATA_ELEMENT_SEPARATOR)
        
        if len(parts) < 2:
            return
        
        date_time_parts = parts[1].split(self.COMPONENT_SEPARATOR)
        
        if not result["business_data"].get("dates"):
            result["business_data"]["dates"] = []
        
        result["business_data"]["dates"].append({
            "qualifier": date_time_parts[0] if date_time_parts else "",
            "value": date_time_parts[1] if len(date_time_parts) > 1 else "",
            "format": date_time_parts[2] if len(date_time_parts) > 2 else ""
        })
    
    def _parse_nad(self, segment: str, result: Dict) -> None:
        """Parse NAD (Name and Address) segment."""
        parts = segment.split(self.DATA_ELEMENT_SEPARATOR)
        
        if len(parts) < 3:
            return
        
        party_type = parts[1]
        party_id = parts[2]
        
        party_data = {"id": party_id}
        
        if party_type == "BY":
            result["business_data"]["buyer"] = party_data
        elif party_type == "SU":
            result["business_data"]["seller"] = party_data
        elif party_type == "DP":
            result["business_data"]["delivery_point"] = party_data
    
    def _parse_lin(self, segment: str) -> Dict[str, Any]:
        """Parse LIN (Line Item) segment."""
        parts = segment.split(self.DATA_ELEMENT_SEPARATOR)
        
        if len(parts) < 2:
            return {}
        
        return {
            "line_number": parts[1] if len(parts) > 1 else "",
            "part_number": parts[5] if len(parts) > 5 else ""
        }
    
    def _parse_qty(self, segment: str) -> Dict[str, Any]:
        """Parse QTY (Quantity) segment."""
        parts = segment.split(self.DATA_ELEMENT_SEPARATOR)
        
        if len(parts) < 2:
            return {}
        
        qty_parts = parts[1].split(self.COMPONENT_SEPARATOR)
        
        return {
            "quantity": int(qty_parts[1]) if len(qty_parts) > 1 and qty_parts[1] else 0,
            "unit": qty_parts[2] if len(qty_parts) > 2 else "EA"
        }
    
    def _parse_pri(self, segment: str) -> Dict[str, Any]:
        """Parse PRI (Price Details) segment."""
        parts = segment.split(self.DATA_ELEMENT_SEPARATOR)
        
        if len(parts) < 2:
            return {}
        
        price_parts = parts[1].split(self.COMPONENT_SEPARATOR)
        
        return {
            "unit_price": float(price_parts[1]) if len(price_parts) > 1 and price_parts[1] else 0.0
        }
    
    def _parse_imd(self, segment: str) -> Dict[str, str]:
        """Parse IMD (Item Description) segment."""
        parts = segment.split(self.DATA_ELEMENT_SEPARATOR)
        
        if len(parts) < 4:
            return {}
        
        return {
            "description": parts[3] if len(parts) > 3 else ""
        }
    
    def _parse_moa(self, segment: str) -> Dict[str, Any]:
        """Parse MOA (Monetary Amount) segment."""
        parts = segment.split(self.DATA_ELEMENT_SEPARATOR)
        
        if len(parts) < 2:
            return {}
        
        amount_parts = parts[1].split(self.COMPONENT_SEPARATOR)
        amount_code = amount_parts[0] if amount_parts else ""
        amount_value = float(amount_parts[1]) if len(amount_parts) > 1 and amount_parts[1] else 0.0
        
        # Code 9 = Total amount
        if amount_code == "9":
            return {"total_amount": amount_value}
        # Code 86 = Tax amount
        elif amount_code == "86":
            return {"tax_amount": amount_value}
        # Code 203 = Net line amount
        elif amount_code == "203":
            return {"line_amount": amount_value}
        
        return {}
    
    def _parse_unt(self, segment: str) -> int:
        """Parse UNT (Message Trailer) segment."""
        parts = segment.split(self.DATA_ELEMENT_SEPARATOR)
        
        if len(parts) < 2:
            return 0
        
        try:
            return int(parts[1])
        except (ValueError, IndexError):
            return 0
