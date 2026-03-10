"""Tests for EDI transformers."""

import json
import pytest
from src.generator.x12_generator import X12Generator
from src.transformer.edi_to_json import EDIToJSON
from src.transformer.edi_to_xml import EDIToXML


class TestEDIToJSON:
    """Test EDI to JSON transformer."""

    def setup_method(self):
        """Set up test fixtures."""
        self.generator = X12Generator()
        self.transformer = EDIToJSON()

    def test_x12_to_json(self):
        """Test X12 to JSON conversion."""
        edi_content = self.generator.generate_850(
            sender_id="TEST-SENDER",
            receiver_id="TEST-RECEIVER",
            po_number="PO-TEST-001"
        )
        result = self.transformer.convert(edi_content)
        parsed = json.loads(result)
        assert "envelope" in parsed
        assert "functional_group" in parsed
        assert "transaction_set" in parsed

    def test_json_output_is_valid(self):
        """Test that JSON output is valid JSON."""
        edi_content = self.generator.generate_850(
            sender_id="TEST-SENDER",
            receiver_id="TEST-RECEIVER",
            po_number="PO-TEST-002"
        )
        result = self.transformer.convert(edi_content)
        try:
            json.loads(result)
            assert True
        except json.JSONDecodeError:
            assert False, "Invalid JSON output"


class TestEDIToXML:
    """Test EDI to XML transformer."""

    def setup_method(self):
        """Set up test fixtures."""
        self.generator = X12Generator()
        self.transformer = EDIToXML()

    def test_x12_to_xml(self):
        """Test X12 to XML conversion."""
        edi_content = self.generator.generate_850(
            sender_id="TEST-SENDER",
            receiver_id="TEST-RECEIVER",
            po_number="PO-TEST-003"
        )
        result = self.transformer.convert(edi_content)
        assert "<EDI>" in result
        assert "850" in result
