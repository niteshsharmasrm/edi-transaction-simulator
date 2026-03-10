"""Tests for EDIFACT generator."""

import pytest
from src.generator.edifact_generator import EDIFACTGenerator


class TestEDIFACTGenerator:
    """Test EDIFACTGenerator class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.generator = EDIFACTGenerator()

    def test_generate_orders(self):
        """Test ORDERS message generation."""
        result = self.generator.generate_orders(
            sender_id="ACME001",
            receiver_id="GSCO001",
            po_number="ORD-TEST-001"
        )
        assert "UNB+" in result
        assert "UNH+" in result
        assert "ORDERS" in result
        assert "ORD-TEST-001" in result
        assert "UNT+" in result
        assert "UNZ+" in result

    def test_generate_invoic(self):
        """Test INVOIC message generation."""
        result = self.generator.generate_invoic(
            sender_id="GSCO001",
            receiver_id="ACME001",
            invoice_number="INV-TEST-001"
        )
        assert "UNB+" in result
        assert "INVOIC" in result
        assert "INV-TEST-001" in result

    def test_edifact_delimiters(self):
        """Test EDIFACT uses correct delimiters."""
        result = self.generator.generate_orders(
            sender_id="ACME001",
            receiver_id="GSCO001",
            po_number="ORD-TEST-002"
        )
        # EDIFACT uses + as data element separator and ' as segment terminator
        assert "+" in result
        assert result.count("'") > 0
