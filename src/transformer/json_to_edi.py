"""Convert JSON documents to EDI format."""

from typing import Dict, Any, List
from src.generator.x12_generator import X12Generator, LineItem, Party


class JSONToEDI:
    """Convert JSON documents to EDI."""
    
    def __init__(self):
        """Initialize transformer."""
        self.x12_generator = X12Generator()
    
    def convert_to_x12_850(self, json_data: Dict[str, Any]) -> str:
        """Convert JSON to X12 850 (Purchase Order).
        
        Args:
            json_data: JSON purchase order data
        
        Returns:
            X12 850 EDI formatted string
        """
        # Extract required fields
        sender_id = json_data.get("sender_id", "1234567890")
        receiver_id = json_data.get("receiver_id", "0987654321")
        po_number = json_data.get("po_number", "PO-2024-001")
        
        # Extract buyer/seller
        buyer_data = json_data.get("buyer", {})
        seller_data = json_data.get("seller", {})
        
        buyer = Party(
            name=buyer_data.get("name", "ACME Corporation"),
            id=buyer_data.get("id", sender_id)
        )
        seller = Party(
            name=seller_data.get("name", "Widget Suppliers Inc"),
            id=seller_data.get("id", receiver_id)
        )
        
        # Extract line items
        line_items = []
        for i, item in enumerate(json_data.get("line_items", []), 1):
            line_items.append(LineItem(
                line_number=i,
                quantity=item.get("quantity", 0),
                unit=item.get("unit", "EA"),
                unit_price=item.get("unit_price", 0.0),
                part_number=item.get("part_number", ""),
                description=item.get("description", "")
            ))
        
        return self.x12_generator.generate_850(
            sender_id=sender_id,
            receiver_id=receiver_id,
            po_number=po_number,
            buyer=buyer,
            seller=seller,
            line_items=line_items if line_items else None
        )
