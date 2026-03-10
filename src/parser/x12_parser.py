"""ANSI X12 EDI document parser."""

from typing import Dict, List, Any, Optional
import re


class X12Parser:
    """Parser for ANSI X12 EDI documents."""
    
    SEGMENT_TERMINATOR = "~"
    ELEMENT_SEPARATOR = "*"
    COMPONENT_SEPARATOR = ":"
    
    def __init__(self):
        """Initialize X12 parser."""
        self.segments = []
        self.envelope_data = {}
    
    def parse(self, edi_content: str) -> Dict[str, Any]:
        """Parse an X12 document into a dictionary.
        
        Args:
            edi_content: Raw X12 EDI document string
        
        Returns:
            Dictionary containing parsed document data
        """
        self.segments = self._extract_segments(edi_content)
        
        result = {
            "message_type": None,
            "standard": "ANSI X12",
            "envelope": {},
            "functional_group": {},
            "transaction_set": {},
            "business_data": {},
            "line_items": [],
            "totals": {}
        }
        
        for segment in self.segments:
            if segment.startswith("ISA"):
                result["envelope"] = self._parse_isa(segment)
            elif segment.startswith("GS"):
                result["functional_group"] = self._parse_gs(segment)
            elif segment.startswith("ST"):
                st_data = self._parse_st(segment)
                result["message_type"] = st_data.get("transaction_set_id")
                result["transaction_set"] = st_data
            elif segment.startswith("BEG"):
                result["business_data"]["beginning"] = self._parse_beg(segment)
            elif segment.startswith("BAK"):
                result["business_data"]["acknowledgment"] = self._parse_bak(segment)
            elif segment.startswith("BIG"):
                result["business_data"]["invoice"] = self._parse_big(segment)
            elif segment.startswith("BSN"):
                result["business_data"]["ship_notice"] = self._parse_bsn(segment)
            elif segment.startswith("N1"):
                self._parse_n1(segment, result)
            elif segment.startswith("PO1"):
                result["line_items"].append(self._parse_po1(segment))
            elif segment.startswith("IT1"):
                result["line_items"].append(self._parse_it1(segment))
            elif segment.startswith("SN1"):
                result["line_items"].append(self._parse_sn1(segment))
            elif segment.startswith("CTT"):
                result["totals"] = self._parse_ctt(segment)
            elif segment.startswith("TDS"):
                result["totals"]["total_amount"] = self._parse_tds(segment)
        
        return result
    
    def _extract_segments(self, edi_content: str) -> List[str]:
        """Extract individual segments from EDI content."""
        # Remove newlines and split by segment terminator
        content = edi_content.replace("\n", "").replace("\r", "")
        segments = content.split(self.SEGMENT_TERMINATOR)
        # Filter out empty segments
        return [seg for seg in segments if seg.strip()]
    
    def _parse_isa(self, segment: str) -> Dict[str, str]:
        """Parse ISA segment."""
        parts = segment.split(self.ELEMENT_SEPARATOR)
        if len(parts) < 13:
            return {}
        
        return {
            "auth_qualifier": parts[1],
            "auth_info": parts[2],
            "sender_qualifier": parts[5],
            "sender_id": parts[6].strip(),
            "receiver_qualifier": parts[7],
            "receiver_id": parts[8].strip(),
            "date": parts[9],
            "time": parts[10],
            "repetition_separator": parts[11],
            "version": parts[12],
            "control_number": parts[13] if len(parts) > 13 else "",
            "ack_requested": parts[14] if len(parts) > 14 else "",
            "test_indicator": parts[15] if len(parts) > 15 else ""
        }
    
    def _parse_gs(self, segment: str) -> Dict[str, str]:
        """Parse GS segment."""
        parts = segment.split(self.ELEMENT_SEPARATOR)
        if len(parts) < 9:
            return {}
        
        return {
            "functional_code": parts[1],
            "application_sender": parts[2],
            "application_receiver": parts[3],
            "date": parts[4],
            "time": parts[5],
            "group_control_number": parts[6],
            "responsibility": parts[7],
            "version": parts[8]
        }
    
    def _parse_st(self, segment: str) -> Dict[str, str]:
        """Parse ST segment."""
        parts = segment.split(self.ELEMENT_SEPARATOR)
        if len(parts) < 3:
            return {}
        
        return {
            "transaction_set_id": parts[1],
            "control_number": parts[2]
        }
    
    def _parse_beg(self, segment: str) -> Dict[str, str]:
        """Parse BEG (Purchase Order) segment."""
        parts = segment.split(self.ELEMENT_SEPARATOR)
        if len(parts) < 6:
            return {}
        
        return {
            "transaction_set_usage_indicator": parts[1],
            "purchase_order_type_code": parts[2],
            "purchase_order_number": parts[3],
            "release_or_revision_number": parts[4],
            "po_date": parts[5]
        }
    
    def _parse_bak(self, segment: str) -> Dict[str, str]:
        """Parse BAK (Acknowledgment) segment."""
        parts = segment.split(self.ELEMENT_SEPARATOR)
        if len(parts) < 5:
            return {}
        
        return {
            "ack_type": parts[1],
            "response_code": parts[2],
            "purchase_order_number": parts[3],
            "date": parts[4]
        }
    
    def _parse_big(self, segment: str) -> Dict[str, str]:
        """Parse BIG (Invoice) segment."""
        parts = segment.split(self.ELEMENT_SEPARATOR)
        if len(parts) < 3:
            return {}
        
        return {
            "invoice_date": parts[1],
            "invoice_number": parts[2]
        }
    
    def _parse_bsn(self, segment: str) -> Dict[str, str]:
        """Parse BSN (Ship Notice) segment."""
        parts = segment.split(self.ELEMENT_SEPARATOR)
        if len(parts) < 4:
            return {}
        
        return {
            "shipment_notification_code": parts[1],
            "shipment_id": parts[2],
            "shipment_date": parts[3]
        }
    
    def _parse_n1(self, segment: str, result: Dict) -> None:
        """Parse N1 (Name) segment."""
        parts = segment.split(self.ELEMENT_SEPARATOR)
        if len(parts) < 3:
            return
        
        party_type = parts[1]
        party_name = parts[2]
        party_id = parts[4] if len(parts) > 4 else ""
        
        party_data = {
            "name": party_name,
            "id": party_id.strip()
        }
        
        if party_type == "BY":
            result["business_data"]["buyer"] = party_data
        elif party_type == "SU":
            result["business_data"]["seller"] = party_data
    
    def _parse_po1(self, segment: str) -> Dict[str, Any]:
        """Parse PO1 (Purchase Order Line Item) segment."""
        parts = segment.split(self.ELEMENT_SEPARATOR)
        if len(parts) < 2:
            return {}
        
        return {
            "line_number": parts[1],
            "quantity": int(parts[2]) if len(parts) > 2 and parts[2] else 0,
            "unit": parts[3] if len(parts) > 3 else "EA",
            "unit_price": float(parts[4]) if len(parts) > 4 and parts[4] else 0.0,
            "part_number": parts[6] if len(parts) > 6 else ""
        }
    
    def _parse_it1(self, segment: str) -> Dict[str, Any]:
        """Parse IT1 (Invoice Line Item) segment."""
        parts = segment.split(self.ELEMENT_SEPARATOR)
        if len(parts) < 2:
            return {}
        
        return {
            "line_number": parts[1],
            "quantity": int(parts[2]) if len(parts) > 2 and parts[2] else 0,
            "unit": parts[3] if len(parts) > 3 else "EA",
            "unit_price": float(parts[4]) if len(parts) > 4 and parts[4] else 0.0,
            "part_number": parts[6] if len(parts) > 6 else ""
        }
    
    def _parse_sn1(self, segment: str) -> Dict[str, Any]:
        """Parse SN1 (Item Detail) segment."""
        parts = segment.split(self.ELEMENT_SEPARATOR)
        if len(parts) < 2:
            return {}
        
        return {
            "line_number": parts[1],
            "quantity": int(parts[2]) if len(parts) > 2 and parts[2] else 0,
            "unit": parts[3] if len(parts) > 3 else "EA"
        }
    
    def _parse_ctt(self, segment: str) -> Dict[str, Any]:
        """Parse CTT (Transaction Totals) segment."""
        parts = segment.split(self.ELEMENT_SEPARATOR)
        if len(parts) < 2:
            return {}
        
        return {
            "line_items_count": int(parts[1]) if parts[1] else 0,
            "total_quantity": int(parts[2]) if len(parts) > 2 and parts[2] else 0
        }
    
    def _parse_tds(self, segment: str) -> float:
        """Parse TDS (Total) segment."""
        parts = segment.split(self.ELEMENT_SEPARATOR)
        if len(parts) < 2:
            return 0.0
        
        try:
            return float(parts[1]) / 100  # Amount is in cents
        except (ValueError, IndexError):
            return 0.0
