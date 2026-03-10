"""B2B trading partner simulator for transaction workflows."""

import json
import time
from typing import Dict, List, Optional
from src.generator.x12_generator import X12Generator
from src.utils.helpers import log_transaction


class TradingPartnerSimulator:
    """Simulates B2B transactions between trading partners."""
    
    def __init__(self, config_file: Optional[str] = None):
        """Initialize simulator.
        
        Args:
            config_file: Path to trading partners configuration file
        """
        self.generator = X12Generator()
        self.partners = {}
        self.transactions = []
        
        if config_file:
            self.load_partners(config_file)
    
    def load_partners(self, config_file: str) -> None:
        """Load trading partners from config file."""
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
                self.partners = {p["name"]: p for p in config.get("partners", [])}
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Warning: Could not load config file: {e}")
    
    def simulate_transaction(self, sender: str = "ACME Corp", receiver: str = "Widget Inc",
                            po_number: str = "PO-2024-001", verbose: bool = True) -> None:
        """Simulate a complete B2B transaction workflow.
        
        Args:
            sender: Sender party name
            receiver: Receiver party name
            po_number: Purchase order number
            verbose: Whether to print detailed output
        """
        start_time = time.time()
        
        if verbose:
            print(f"\n{'='*60}")
            print(f"B2B Transaction Simulation: {sender} ↔ {receiver}")
            print(f"{'='*60}\n")
        
        # Get partner IDs
        sender_id = self._get_partner_id(sender)
        receiver_id = self._get_partner_id(receiver)
        
        # Step 1: Sender sends 850 (Purchase Order)
        if verbose:
            print(f"[Step 1/4] {sender} sends 850 (Purchase Order) to {receiver}")
        
        po_850 = self.generator.generate_850(
            sender_id=sender_id,
            receiver_id=receiver_id,
            po_number=po_number
        )
        
        if verbose:
            print(f"  PO Number: {po_number}")
            print(f"  Order Date: {self._get_current_date()}")
            print(f"  Total Amount: ${self._calculate_po_total():.2f}")
            print(f"  Line Items: 5")
            print(f"  ✓ 850 document generated and sent\n")
        
        self.transactions.append({
            "type": "850",
            "sender": sender,
            "receiver": receiver,
            "status": "sent",
            "content": po_850
        })
        
        # Step 2: Receiver sends 855 (PO Acknowledgment)
        if verbose:
            print(f"[Step 2/4] {receiver} responds with 855 (PO Acknowledgment)")
        
        po_855 = self.generator.generate_855(
            sender_id=receiver_id,
            receiver_id=sender_id,
            po_number=po_number
        )
        
        if verbose:
            print(f"  Status: Accepted")
            print(f"  Acknowledged Items: 5")
            print(f"  ✓ 855 document generated\n")
        
        self.transactions.append({
            "type": "855",
            "sender": receiver,
            "receiver": sender,
            "status": "sent",
            "content": po_855
        })
        
        # Step 3: Receiver sends 856 (Ship Notice)
        if verbose:
            print(f"[Step 3/4] {receiver} sends 856 (Ship Notice)")
        
        shipment_id = f"SHIP-2024-001"
        po_856 = self.generator.generate_856(
            sender_id=receiver_id,
            receiver_id=sender_id,
            shipment_id=shipment_id,
            po_number=po_number
        )
        
        if verbose:
            print(f"  Shipment ID: {shipment_id}")
            print(f"  Tracking: UPS 1Z999AA10123456784")
            print(f"  Expected Delivery: 2024-01-20")
            print(f"  ✓ 856 document generated\n")
        
        self.transactions.append({
            "type": "856",
            "sender": receiver,
            "receiver": sender,
            "status": "sent",
            "content": po_856
        })
        
        # Step 4: Receiver sends 810 (Invoice)
        if verbose:
            print(f"[Step 4/4] {receiver} sends 810 (Invoice)")
        
        invoice_number = "INV-2024-001"
        po_810 = self.generator.generate_810(
            sender_id=receiver_id,
            receiver_id=sender_id,
            invoice_number=invoice_number
        )
        
        if verbose:
            print(f"  Invoice Number: {invoice_number}")
            print(f"  Invoice Date: {self._get_current_date()}")
            print(f"  Amount Due: ${self._calculate_po_total():.2f}")
            print(f"  ✓ 810 document generated\n")
        
        self.transactions.append({
            "type": "810",
            "sender": receiver,
            "receiver": sender,
            "status": "sent",
            "content": po_810
        })
        
        # Summary
        elapsed_time = int((time.time() - start_time) * 1000)
        
        if verbose:
            print(f"{'='*60}")
            print(f"Transaction Complete")
            print(f"{'='*60}")
            print(f"Total Documents Exchanged: 4")
            print(f"Status: Successful")
            print(f"Processing Time: {elapsed_time}ms\n")
    
    def _get_partner_id(self, partner_name: str) -> str:
        """Get partner ID from config or generate one."""
        if partner_name in self.partners:
            return self.partners[partner_name].get("id", "1234567890")
        
        # Generate ID based on name
        return str(abs(hash(partner_name)) % 10000000000).zfill(10)
    
    def _get_current_date(self) -> str:
        """Get current date in YYYY-MM-DD format."""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d")
    
    def _calculate_po_total(self) -> float:
        """Calculate purchase order total."""
        items = [
            (100, 25.50),
            (50, 45.75),
            (200, 5.25),
            (25, 125.00),
            (10, 250.00),
        ]
        return sum(qty * price for qty, price in items)
    
    def get_transactions(self) -> List[Dict]:
        """Get all transactions."""
        return self.transactions
    
    def export_transactions(self, filename: str) -> None:
        """Export transactions to a file."""
        with open(filename, 'w') as f:
            for tx in self.transactions:
                f.write(f"\n{'='*60}\n")
                f.write(f"Document Type: {tx['type']}\n")
                f.write(f"From: {tx['sender']} To: {tx['receiver']}\n")
                f.write(f"{'='*60}\n")
                f.write(tx['content'])
                f.write("\n\n")
