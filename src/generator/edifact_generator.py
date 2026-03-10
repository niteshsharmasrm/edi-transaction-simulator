"""UN/EDIFACT EDI document generator for ORDERS, ORDRSP, INVOIC, DESADV messages."""

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime

from src.utils.helpers import get_current_date


@dataclass
class EDIFACTLineItem:
    """Represents a line item in an EDIFACT document."""
    line_number: int
    part_number: str
    description: str
    quantity: int
    unit: str = "EA"
    unit_price: float = 0.0
    
    @property
    def total(self) -> float:
        """Calculate line item total."""
        return self.quantity * self.unit_price


class EDIFACTGenerator:
    """Generator for UN/EDIFACT EDI documents."""
    
    EDIFACT_VERSION = "D:96A:UN:EANCOM"
    DATA_ELEMENT_SEPARATOR = "+"
    COMPONENT_SEPARATOR = ":"
    SEGMENT_TERMINATOR = "'"
    RELEASE_INDICATOR = "?"
    
    def __init__(self):
        """Initialize EDIFACT generator."""
        self.message_count = 0
        self.interchange_count = 0
    
    def generate_orders(self, sender_id: str, receiver_id: str, po_number: str,
                       line_items: Optional[List[EDIFACTLineItem]] = None) -> str:
        """Generate an EDIFACT ORDERS message.
        
        Args:
            sender_id: Sender party ID
            receiver_id: Receiver party ID
            po_number: Purchase order number
            line_items: List of line items
        
        Returns:
            EDIFACT ORDERS formatted string
        """
        if line_items is None:
            line_items = self._generate_sample_line_items()
        
        self.message_count += 1
        self.interchange_count += 1
        
        segments = []
        
        # UNB - Interchange Header
        segments.append(self._generate_unb_segment(sender_id, receiver_id))
        
        # UNH - Message Header
        segments.append(self._generate_unh_segment(self.message_count, "ORDERS"))
        
        # BGM - Beginning of Message
        order_date = get_current_date()
        segments.append(f"BGM+220+{po_number}+9'{order_date[4:6]}{order_date[2:4]}{order_date[:2]}'")
        
        # DTM - Date/Time Period
        segments.append(f"DTM+137:{order_date}:102'")
        
        # NAD - Name and Address
        segments.append(f"NAD+BY+{sender_id}::92'")  # Buyer
        segments.append(f"NAD+SU+{receiver_id}::92'")  # Supplier
        
        # LIN - Line Item
        for line in line_items:
            segments.append(f"LIN+{line.line_number}++++{line.part_number}'")
            segments.append(f"IMD+++{line.description}'")
            segments.append(f"QTY+1:{line.quantity}:{line.unit}'")
            segments.append(f"PRI+AAA+{line.unit_price}:{line.unit}'")
        
        # UNS - Service String Advice
        segments.append("UNS+S'")
        
        # MOA - Monetary Amount
        total_amount = sum(item.total for item in line_items)
        segments.append(f"MOA+9+{total_amount}:EUR'")
        
        # UNT - Message Trailer
        segments.append(self._generate_unt_segment(len(segments) + 1, self.message_count))
        
        # UNZ - Interchange Trailer
        segments.append(self._generate_unz_segment())
        
        return self.SEGMENT_TERMINATOR.join(segments) + self.SEGMENT_TERMINATOR
    
    def generate_ordrsp(self, sender_id: str, receiver_id: str, po_number: str,
                       line_items: Optional[List[EDIFACTLineItem]] = None) -> str:
        """Generate an EDIFACT ORDRSP (Order Response) message."""
        if line_items is None:
            line_items = self._generate_sample_line_items()
        
        self.message_count += 1
        self.interchange_count += 1
        
        segments = []
        
        # UNB - Interchange Header
        segments.append(self._generate_unb_segment(sender_id, receiver_id))
        
        # UNH - Message Header
        segments.append(self._generate_unh_segment(self.message_count, "ORDRSP"))
        
        # BGM - Beginning of Message
        order_date = get_current_date()
        segments.append(f"BGM+231+{po_number}+9'{order_date[4:6]}{order_date[2:4]}{order_date[:2]}'")  # 231 = Order Response
        
        # DTM - Date/Time
        segments.append(f"DTM+137:{order_date}:102'")
        
        # NAD - Parties
        segments.append(f"NAD+SU+{sender_id}::92'")  # Supplier (responder)
        segments.append(f"NAD+BY+{receiver_id}::92'")  # Buyer
        
        # LIN - Line Items with status
        for line in line_items:
            segments.append(f"LIN+{line.line_number}++++{line.part_number}'")
            segments.append(f"QTY+1:{line.quantity}:{line.unit}'")
            segments.append(f"PRI+AAA+{line.unit_price}:{line.unit}'")
            # LINSTAT - Line status (accepted)
            segments.append("LINSTAT+1+1+AR'")  # AR = Accepted and Ready
        
        # UNS - Service String
        segments.append("UNS+S'")
        
        # MOA - Total Amount
        total_amount = sum(item.total for item in line_items)
        segments.append(f"MOA+9+{total_amount}:EUR'")
        
        # UNT - Message Trailer
        segments.append(self._generate_unt_segment(len(segments) + 1, self.message_count))
        
        # UNZ - Interchange Trailer
        segments.append(self._generate_unz_segment())
        
        return self.SEGMENT_TERMINATOR.join(segments) + self.SEGMENT_TERMINATOR
    
    def generate_invoic(self, sender_id: str, receiver_id: str, invoice_number: str,
                       line_items: Optional[List[EDIFACTLineItem]] = None) -> str:
        """Generate an EDIFACT INVOIC (Invoice) message."""
        if line_items is None:
            line_items = self._generate_sample_line_items()
        
        self.message_count += 1
        self.interchange_count += 1
        
        segments = []
        invoice_date = get_current_date()
        
        # UNB - Interchange Header
        segments.append(self._generate_unb_segment(sender_id, receiver_id))
        
        # UNH - Message Header
        segments.append(self._generate_unh_segment(self.message_count, "INVOIC"))
        
        # BGM - Invoice
        segments.append(f"BGM+380+{invoice_number}+9'{invoice_date[4:6]}{invoice_date[2:4]}{invoice_date[:2]}'")  # 380 = Invoice
        
        # DTM - Date/Time
        segments.append(f"DTM+137:{invoice_date}:102'")
        segments.append("DTM+13+00000000:204'")  # Tax Point Date
        
        # NAD - Parties
        segments.append(f"NAD+SU+{sender_id}::92'")  # Supplier (Invoicer)
        segments.append(f"NAD+BY+{receiver_id}::92'")  # Buyer
        
        # LIN - Invoice Line Items
        for line in line_items:
            segments.append(f"LIN+{line.line_number}++++{line.part_number}'")
            segments.append(f"IMD+++{line.description}'")
            segments.append(f"QTY+1:{line.quantity}:{line.unit}'")
            segments.append(f"PRI+AAA+{line.unit_price}:{line.unit}'")
            line_amount = line.total
            segments.append(f"MOA+203+{line_amount}:EUR'")  # Net line amount
        
        # UNS - Service String
        segments.append("UNS+S'")
        
        # Totals
        total_amount = sum(item.total for item in line_items)
        segments.append(f"MOA+9+{total_amount}:EUR'")  # Total amount due
        segments.append(f"MOA+86+0:EUR'")  # Total tax amount (0 for simplification)
        
        # UNT - Message Trailer
        segments.append(self._generate_unt_segment(len(segments) + 1, self.message_count))
        
        # UNZ - Interchange Trailer
        segments.append(self._generate_unz_segment())
        
        return self.SEGMENT_TERMINATOR.join(segments) + self.SEGMENT_TERMINATOR
    
    def generate_desadv(self, sender_id: str, receiver_id: str, shipment_id: str,
                       line_items: Optional[List[EDIFACTLineItem]] = None) -> str:
        """Generate an EDIFACT DESADV (Dispatch Advice) message."""
        if line_items is None:
            line_items = self._generate_sample_line_items()
        
        self.message_count += 1
        self.interchange_count += 1
        
        segments = []
        ship_date = get_current_date()
        
        # UNB - Interchange Header
        segments.append(self._generate_unb_segment(sender_id, receiver_id))
        
        # UNH - Message Header
        segments.append(self._generate_unh_segment(self.message_count, "DESADV"))
        
        # BGM - Despatch Advice
        segments.append(f"BGM+351+{shipment_id}+9'{ship_date[4:6]}{ship_date[2:4]}{ship_date[:2]}'")  # 351 = Despatch advice
        
        # DTM - Date/Time
        segments.append(f"DTM+137:{ship_date}:102'")
        
        # NAD - Parties
        segments.append(f"NAD+SU+{sender_id}::92'")  # Supplier/Shipper
        segments.append(f"NAD+BY+{receiver_id}::92'")  # Buyer/Consignee
        
        # LIN - Shipment Line Items
        for line in line_items:
            segments.append(f"LIN+{line.line_number}++++{line.part_number}'")
            segments.append(f"QTY+1:{line.quantity}:{line.unit}'")
        
        # UNS - Service String
        segments.append("UNS+S'")
        
        # MOA - Monetary Amount
        total_amount = sum(item.total for item in line_items)
        segments.append(f"MOA+9+{total_amount}:EUR'")
        
        # UNT - Message Trailer
        segments.append(self._generate_unt_segment(len(segments) + 1, self.message_count))
        
        # UNZ - Interchange Trailer
        segments.append(self._generate_unz_segment())
        
        return self.SEGMENT_TERMINATOR.join(segments) + self.SEGMENT_TERMINATOR
    
    def _generate_unb_segment(self, sender_id: str, receiver_id: str) -> str:
        """Generate UNB (Interchange Control Header) segment."""
        now = datetime.now()
        timestamp = now.strftime("%y%m%d:%H%M")
        return (f"UNB+UNOC:3+{sender_id}+{receiver_id}+{timestamp}+"
                f"{str(self.interchange_count).zfill(9)}++EANCOM:D:96A:UN'")
    
    def _generate_unh_segment(self, message_ref: int, message_type: str) -> str:
        """Generate UNH (Message Header) segment."""
        return f"UNH+{str(message_ref).zfill(9)}+{message_type}:D:96A:UN:EAN008'"
    
    def _generate_unt_segment(self, segment_count: int, message_ref: int) -> str:
        """Generate UNT (Message Trailer) segment."""
        return f"UNT+{segment_count}+{str(message_ref).zfill(9)}"
    
    def _generate_unz_segment(self) -> str:
        """Generate UNZ (Interchange Trailer) segment."""
        return f"UNZ+{self.message_count}+{str(self.interchange_count).zfill(9)}"
    
    def _generate_sample_line_items(self) -> List[EDIFACTLineItem]:
        """Generate sample line items for demonstration."""
        parts = [
            ("WDG-001", "Standard Widget", 100, 25.50),
            ("WDG-002", "Premium Widget", 50, 45.75),
            ("ACC-001", "Widget Accessory", 200, 5.25),
        ]
        
        items = []
        for i, (part_num, desc, qty, price) in enumerate(parts, 1):
            items.append(EDIFACTLineItem(
                line_number=i,
                part_number=part_num,
                description=desc,
                quantity=qty,
                unit="EA",
                unit_price=price
            ))
        
        return items
