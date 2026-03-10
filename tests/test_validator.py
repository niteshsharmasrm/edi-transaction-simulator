"""Tests for EDI validator."""

import pytest
from src.validator.edi_validator import EDIValidator, ValidationResult
from src.generator.x12_generator import X12Generator
from src.generator.edifact_generator import EDIFACTGenerator


class TestEDIValidator:
    """Test EDIValidator class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.validator = EDIValidator()
        self.x12_gen = X12Generator()
        self.edifact_gen = EDIFACTGenerator()
    
    def test_validate_valid_x12_850(self):
        """Test validating a valid X12 850 document."""
        edi = self.x12_gen.generate_850(
            "1234567890",
            "0987654321",
            "PO-2024-001"
        )
        
        result = self.validator.validate_x12(edi)
        
        assert result.is_valid
        assert result.message_type == "850"
        assert result.standard == "ANSI X12"
        assert len(result.errors) == 0
    
    def test_validate_valid_x12_810(self):
        """Test validating a valid X12 810 document."""
        edi = self.x12_gen.generate_810(
            "0987654321",
            "1234567890",
            "INV-2024-001"
        )
        
        result = self.validator.validate_x12(edi)
        
        assert result.is_valid
        assert result.message_type == "810"
    
    def test_validate_invalid_x12_missing_isa(self):
        """Test validating X12 document with missing ISA."""
        edi = "GS*PO*SENDER*RECEIVER*20240115*093045*001*X*004010~"
        
        result = self.validator.validate_x12(edi)
        
        assert not result.is_valid
        assert len(result.errors) > 0
    
    def test_validate_valid_edifact_orders(self):
        """Test validating a valid EDIFACT ORDERS document."""
        edi = self.edifact_gen.generate_orders(
            "1234567890",
            "0987654321",
            "PO-2024-001"
        )
        
        result = self.validator.validate_edifact(edi)
        
        assert result.is_valid
        assert result.message_type == "ORDERS"
        assert result.standard == "UN/EDIFACT"
    
    def test_validate_valid_edifact_invoic(self):
        """Test validating a valid EDIFACT INVOIC document."""
        edi = self.edifact_gen.generate_invoic(
            "0987654321",
            "1234567890",
            "INV-2024-001"
        )
        
        result = self.validator.validate_edifact(edi)
        
        assert result.is_valid
        assert result.message_type == "INVOIC"
    
    def test_validation_result_add_error(self):
        """Test adding errors to ValidationResult."""
        result = ValidationResult(is_valid=True)
        result.add_error("Test error")
        
        assert len(result.errors) == 1
        assert result.errors[0] == "Test error"
    
    def test_validation_result_add_warning(self):
        """Test adding warnings to ValidationResult."""
        result = ValidationResult(is_valid=True)
        result.add_warning("Test warning")
        
        assert len(result.warnings) == 1
        assert result.warnings[0] == "Test warning"
