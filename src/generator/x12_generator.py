"""ANSI X12 EDI document generator for 850, 855, 810, 856 messages."""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
import datetime
import random

from src.utils.helpers import (
    generate_control_number, get_current_datetime, get_current_date,
    pad_field, format_currency
)


@dataclass
class LineItem:
    """Represents a line item in an X12 document."""
    line_number: int
    quantity: int
    unit: str = "EA"
    unit_price: float = 0.0
    part_number: str = ""
    description: str = ""
    
    @property
    def total(self) -> float:
        """Calculate line item total."""
        return self.quantity * self.unit_price


@dataclass
class Party:
    """Represents a trading party (buyer/seller)."""
    name: str
    id: str
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None


@dataclass
class X12Document:
    """Represents an X12 EDI document."""
    message_type: str
    sender_id: str
    receiver_id: str
    po_number: Optional[str] = None
    date: Optional[str] = None
    buyer: Optional[Party] = None
    seller: Optional[Party] = None
    line_items: List[LineItem] = field(default_factory=list)
    control_number: str = ""
    interchange_id: str = ""
    
    def to_edi(self) -> str:
        """Generate EDI representation of the document."""
        raise NotImplementedError("Subclasses must implement to_edi()")


class X12Generator:
    """Generator for ANSI X12 EDI documents."""
    
    X12_VERSION = "004010"
    ISA_ELEMENT_SEPARATOR = "*"
    ISA_SEGMENT_TERMINATOR = "~"
    ISA_COMPONENT_SEPARATOR = ":"
    
    def __init__(self):
        """Initialize X12 generator."""
        self.interchange_count = 0
        self.group_count = 0
        self.transaction_count = 0
        self.current_datetime = get_current_datetime()
    
    def generate_850(self, sender_id: str, receiver_id: str, po_number: str,
                    buyer: Optional[Party] = None, seller: Optional[Party] = None,
                    line_items: Optional[List[LineItem]] = None) -> str:
        """Generate an X12 850 Purchase Order document.
        
        Args:
            sender_id: Interchange sender ID
            receiver_id: Interchange receiver ID
            po_number: Purchase order number
            buyer: Buyer party information
            seller: Seller party information
            line_items: List of line items
        
        Returns:
            X12 850 EDI formatted string
        """
        if buyer is None:
            buyer = Party("ACME Corporation", sender_id, "123 Main St", "New York", "NY", "10001")
        if seller is None:
            seller = Party("Widget Suppliers Inc", receiver_id, "456 Oak Ave", "Los Angeles", "CA", "90001")
        if line_items is None:
            line_items = self._generate_sample_line_items()
        
        isa = self._generate_isa_segment(sender_id, receiver_id)
        gs = self._generate_gs_segment("PO", sender_id, receiver_id, "850")
        st = self._generate_st_segment("850")
        
        # Business segments
        beg = self._generate_beg_segment(po_number)
        n1_buyer = self._generate_n1_segment("BY", buyer)
        n1_seller = self._generate_n1_segment("SU", seller)
        
        # Line items
        po1_segments = []
        for line in line_items:
            po1_segments.append(self._generate_po1_segment(line))
        
        # Summary
        total_quantity = sum(item.quantity for item in line_items)
        ctt = self._generate_ctt_segment(len(line_items), total_quantity)
        
        se = self._generate_se_segment("850", len(line_items) + 6)  # +6 for BEG, N1s, CTT
        ge = self._generate_ge_segment()
        iea = self._generate_iea_segment()
        
        return (f"{isa}~\n{gs}~\n{st}~\n{beg}~\n{n1_buyer}~\n{n1_seller}~\n"
                f"{'~\n'.join(po1_segments)}~\n{ctt}~\n{se}~\n{ge}~\n{iea}~")
    
    def generate_855(self, sender_id: str, receiver_id: str, po_number: str,
                    line_items: Optional[List[LineItem]] = None) -> str:
        """Generate an X12 855 Purchase Order Acknowledgment document."""
        if line_items is None:
            line_items = self._generate_sample_line_items()
        
        isa = self._generate_isa_segment(sender_id, receiver_id)
        gs = self._generate_gs_segment("PO", sender_id, receiver_id, "855")
        st = self._generate_st_segment("855")
        
        # BAK segment (Purchase Order Acknowledgment)
        bak_segments = [
            f"BAK*00*AC*{po_number}*20240115*1",  # Type 00, Status AC (Accepted)
        ]
        
        # N1 segments for seller/buyer
        n1_seller = self._generate_n1_segment("SU", Party("Widget Suppliers Inc", sender_id))
        n1_buyer = self._generate_n1_segment("BY", Party("ACME Corporation", receiver_id))
        
        # PO1 segments for acknowledged items
        po1_segments = []
        for line in line_items:
            po1_segments.append(self._generate_po1_segment(line))
        
        total_quantity = sum(item.quantity for item in line_items)
        ctt = self._generate_ctt_segment(len(line_items), total_quantity)
        
        se = self._generate_se_segment("855", len(line_items) + 6)
        ge = self._generate_ge_segment()
        iea = self._generate_iea_segment()
        
        return (f"{isa}~\n{gs}~\n{st}~\n{'~\n'.join(bak_segments)}~\n"
                f"{n1_seller}~\n{n1_buyer}~\n{'~\n'.join(po1_segments)}~\n"
                f"{ctt}~\n{se}~\n{ge}~\n{iea}~")
    
    def generate_810(self, sender_id: str, receiver_id: str, invoice_number: str,
                    line_items: Optional[List[LineItem]] = None) -> str:
        """Generate an X12 810 Invoice document."""
        if line_items is None:
            line_items = self._generate_sample_line_items()
        
        isa = self._generate_isa_segment(sender_id, receiver_id)
        gs = self._generate_gs_segment("IN", sender_id, receiver_id, "810")
        st = self._generate_st_segment("810")
        
        # BIG segment (Beginning Segment for Invoice)
        invoice_date = get_current_date()
        big = f"BIG*{invoice_date}*{invoice_number}*20240115*DUE*Net 30"
        
        n1_seller = self._generate_n1_segment("SU", Party("Widget Suppliers Inc", sender_id))
        n1_buyer = self._generate_n1_segment("BY", Party("ACME Corporation", receiver_id))
        
        # IT1 segments (Invoice Line Item)
        it1_segments = []
        for line in line_items:
            it1_segments.append(self._generate_it1_segment(line))
        
        # Calculate totals
        total_quantity = sum(item.quantity for item in line_items)
        total_amount = sum(item.total for item in line_items)
        
        ctt = self._generate_ctt_segment(len(line_items), total_quantity)
        tds = f"TDS*{format_currency(total_amount)}"  # Total amount
        
        se = self._generate_se_segment("810", len(line_items) + 7)
        ge = self._generate_ge_segment()
        iea = self._generate_iea_segment()
        
        return (f"{isa}~\n{gs}~\n{st}~\n{big}~\n{n1_seller}~\n{n1_buyer}~\n"
                f"{'~\n'.join(it1_segments)}~\n{ctt}~\n{tds}~\n{se}~\n{ge}~\n{iea}~")
    
    def generate_856(self, sender_id: str, receiver_id: str, shipment_id: str,
                    po_number: Optional[str] = None, line_items: Optional[List[LineItem]] = None) -> str:
        """Generate an X12 856 Ship Notice/Manifest (ASN) document."""
        if line_items is None:
            line_items = self._generate_sample_line_items()
        
        isa = self._generate_isa_segment(sender_id, receiver_id)
        gs = self._generate_gs_segment("SH", sender_id, receiver_id, "856")
        st = self._generate_st_segment("856")
        
        # BSN segment (Beginning Segment for Ship Notice)
        ship_date = get_current_date()
        bsn = f"BSN*00*{shipment_id}*{ship_date}*{get_current_datetime()[-4:]}"
        
        # HL segments (Hierarchical Level)
        hl_header = "HL*1**S"  # Shipment level
        hl_items = "HL*2*1*O"  # Order items
        
        # SN1 segments (Item Detail)
        sn1_segments = []
        for line in line_items:
            sn1_segments.append(f"SN1*{line.line_number}*{line.quantity}*{line.unit}")
        
        total_quantity = sum(item.quantity for item in line_items)
        ctt = self._generate_ctt_segment(len(line_items), total_quantity)
        
        # Optional tracking
        ref_tracking = f"REF*CN*UPS1Z999AA10123456784"
        
        se = self._generate_se_segment("856", len(line_items) + 8)
        ge = self._generate_ge_segment()
        iea = self._generate_iea_segment()
        
        return (f"{isa}~\n{gs}~\n{st}~\n{bsn}~\n{hl_header}~\n{hl_items}~\n"
                f"{'~\n'.join(sn1_segments)}~\n{ctt}~\n{ref_tracking}~\n{se}~\n{ge}~\n{iea}~")
    
    def _generate_isa_segment(self, sender_id: str, receiver_id: str) -> str:
        """Generate ISA (Interchange Control Header) segment."""
        self.interchange_count += 1
        timestamp = get_current_datetime()
        
        return (f"ISA*00*          *00*          *01*{pad_field(sender_id, 15)}*01*"
                f"{pad_field(receiver_id, 15)}*{timestamp[:6]}*{timestamp[6:]}*U*"
                f"{self.X12_VERSION}*{str(self.interchange_count).zfill(9)}*0*T*:")
    
    def _generate_gs_segment(self, functional_code: str, sender: str, receiver: str, 
                            message_type: str) -> str:
        """Generate GS (Functional Group Header) segment."""
        self.group_count += 1
        date = get_current_date()
        time = get_current_datetime()[8:12]
        
        return (f"GS*{functional_code}*{sender}*{receiver}*{date}*{time}*"
                f"{str(self.group_count).zfill(9)}*X*{self.X12_VERSION}")
    
    def _generate_st_segment(self, transaction_set_id: str) -> str:
        """Generate ST (Transaction Set Header) segment."""
        self.transaction_count += 1
        return f"ST*{transaction_set_id}*{str(self.transaction_count).zfill(4)}"
    
    def _generate_beg_segment(self, po_number: str) -> str:
        """Generate BEG (Beginning Segment for Purchase Order) segment."""
        return f"BEG*00*SA*{po_number}**{get_current_date()}"
    
    def _generate_n1_segment(self, code: str, party: Party) -> str:
        """Generate N1 (Name) segment for buyer/seller."""
        return f"N1*{code}*{party.name}*1*{party.id}"
    
    def _generate_po1_segment(self, item: LineItem) -> str:
        """Generate PO1 (Baseline Item Data) segment."""
        price_str = f"{item.unit_price:.2f}".replace(".", "")
        return (f"PO1*{item.line_number}*{item.quantity}*{item.unit}*"
                f"{item.unit_price}*UP*{item.part_number}")
    
    def _generate_it1_segment(self, item: LineItem) -> str:
        """Generate IT1 (Baseline Item Data - Invoice) segment."""
        return (f"IT1*{item.line_number}*{item.quantity}*{item.unit}*"
                f"{item.unit_price}*UP*{item.part_number}")
    
    def _generate_ctt_segment(self, item_count: int, quantity_total: int) -> str:
        """Generate CTT (Transaction Totals) segment."""
        return f"CTT*{item_count}*{quantity_total}"
    
    def _generate_se_segment(self, transaction_set_id: str, segment_count: int) -> str:
        """Generate SE (Transaction Set Trailer) segment."""
        return f"SE*{segment_count}*{str(self.transaction_count).zfill(4)}"
    
    def _generate_ge_segment(self) -> str:
        """Generate GE (Functional Group Trailer) segment."""
        return f"GE*1*{str(self.group_count).zfill(9)}"
    
    def _generate_iea_segment(self) -> str:
        """Generate IEA (Interchange Control Trailer) segment."""
        return f"IEA*1*{str(self.interchange_count).zfill(9)}"
    
    def _generate_sample_line_items(self) -> List[LineItem]:
        """Generate sample line items for demonstration."""
        parts = [
            ("WDG-001", "Standard Widget", 100, 25.50),
            ("WDG-002", "Premium Widget", 50, 45.75),
            ("ACC-001", "Widget Accessory", 200, 5.25),
            ("SUP-001", "Widget Support Kit", 25, 125.00),
            ("DEL-001", "Widget Delivery Kit", 10, 250.00),
        ]
        
        items = []
        for i, (part_num, desc, qty, price) in enumerate(parts, 1):
            items.append(LineItem(
                line_number=i,
                quantity=qty,
                unit="EA",
                unit_price=price,
                part_number=part_num,
                description=desc
            ))
        
        return items
