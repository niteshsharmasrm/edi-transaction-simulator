"""Tests for X12 generator."""

import pytest
from src.generator.x12_generator import X12Generator, LineItem, Party


class TestX12Generator:
    """Test X12Generator class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.generator = X12Generator()
    
    def test_generate_850(self):
        """Test generating 850 document."""
        edi = self.generator.generate_850(
            "1234567890",
            "0987654321",
            "PO-2024-001"
        )
        
        assert "ISA" in edi
        assert "GS" in edi
        assert "ST*850" in edi
        assert "BEG" in edi
        assert "PO1" in edi
        assert "CTT" in edi
        assert "SE" in edi
        assert "GE" in edi
        assert "IEA" in edi
    
    def test_generate_855(self):
        """Test generating 855 document."""
        edi = self.generator.generate_855(
            "0987654321",
            "1234567890",
            "PO-2024-001"
        )
        
        assert "ISA" in edi
        assert "ST*855" in edi
        assert "BAK" in edi
    
    def test_generate_810(self):
        """Test generating 810 document."""
        edi = self.generator.generate_810(
            "0987654321",
            "1234567890",
            "INV-2024-001"
        )
        
        assert "ISA" in edi
        assert "ST*810" in edi
        assert "BIG" in edi
        assert "IT1" in edi
        assert "TDS" in edi
    
    def test_generate_856(self):
        """Test generating 856 document."""
        edi = self.generator.generate_856(
            "0987654321",
            "1234567890",
            "SHIP-2024-001"
        )
        
        assert "ISA" in edi
        assert "ST*856" in edi
        assert "BSN" in edi
        assert "SN1" in edi
    
    def test_line_item_total(self):
        """Test line item total calculation."""
        item = LineItem(
            line_number=1,
            quantity=100,
            unit="EA",
            unit_price=25.50
        )
        
        assert item.total == 2550.0
    
    def test_custom_line_items(self):
        """Test generating with custom line items."""
        items = [
            LineItem(1, 50, "EA", 100.00, "PART-001", "Part 1"),
            LineItem(2, 25, "EA", 200.00, "PART-002", "Part 2"),
        ]
        
        edi = self.generator.generate_850(
            "1234567890",
            "0987654321",
            "PO-2024-001",
            line_items=items
        )
        
        assert "PO1*1*50" in edi
        assert "PO1*2*25" in edi
        assert "PART-001" in edi
        assert "PART-002" in edi
