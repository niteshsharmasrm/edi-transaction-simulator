"""EDI document validator for X12 and EDIFACT formats."""

from dataclasses import dataclass
from typing import List, Dict, Any


@dataclass
class ValidationResult:
    """Represents the result of EDI validation."""
    is_valid: bool
    message_type: str = ""
    standard: str = ""
    errors: List[str] = None
    warnings: List[str] = None

    def __post_init__(self):
        if self.errors is None:
            self.errors = []
        if self.warnings is None:
            self.warnings = []

    def add_error(self, error: str) -> None:
        self.errors.append(error)

    def add_warning(self, warning: str) -> None:
        self.warnings.append(warning)


class EDIValidator:
    """Validator for EDI documents."""

    X12_REQUIRED_SEGMENTS = {
        "850": ["ISA", "GS", "ST", "BEG", "N1", "PO1", "CTT", "SE", "GE", "IEA"],
        "855": ["ISA", "GS", "ST", "BAK", "N1", "PO1", "CTT", "SE", "GE", "IEA"],
        "810": ["ISA", "GS", "ST", "BIG", "N1", "IT1", "CTT", "SE", "GE", "IEA"],
        "856": ["ISA", "GS", "ST", "BSN", "HL", "SN1", "CTT", "SE", "GE", "IEA"],
    }

    EDIFACT_REQUIRED_SEGMENTS = {
        "ORDERS": ["UNB", "UNH", "BGM", "DTM", "NAD", "LIN", "QTY", "MOA", "UNT", "UNZ"],
        "ORDRSP": ["UNB", "UNH", "BGM", "DTM", "NAD", "LIN", "QTY", "MOA", "UNT", "UNZ"],
        "INVOIC": ["UNB", "UNH", "BGM", "DTM", "NAD", "LIN", "QTY", "MOA", "UNT", "UNZ"],
        "DESADV": ["UNB", "UNH", "BGM", "DTM", "NAD", "LIN", "MOA", "UNT", "UNZ"],
    }

    def validate_x12(self, edi_content: str, strict: bool = False) -> ValidationResult:
        """Validate an X12 EDI document."""
        result = ValidationResult(is_valid=True, standard="ANSI X12")

        if not edi_content.strip().startswith("ISA"):
            result.add_error("Missing ISA segment at beginning of document")
            result.is_valid = False
            return result

        # Normalize: strip newlines before splitting on ~ segment terminator
        clean_content = edi_content.replace("\n", "").replace("\r", "")
        segments = [seg.strip() for seg in clean_content.split("~") if seg.strip()]

        # FIX: Use split("*")[0] to extract segment tag (handles 2-char tags like GS, ST, SE, GE)
        # seg[:3] incorrectly captures the * delimiter for 2-letter segment IDs
        segment_tags = [seg.split("*")[0] for seg in segments]

        # Validate envelope structure
        for required_tag in ["ISA", "GS", "ST", "SE", "GE", "IEA"]:
            if required_tag not in segment_tags:
                result.add_error(f"{required_tag} segment not found")
                result.is_valid = False

        # Get message type from ST segment
        for segment in segments:
            if segment.startswith("ST"):
                parts = segment.split("*")
                if len(parts) >= 2:
                    result.message_type = parts[1]
                    break

        # Warn about missing message-type-specific segments
        if result.message_type in self.X12_REQUIRED_SEGMENTS:
            missing = [s for s in self.X12_REQUIRED_SEGMENTS[result.message_type]
                       if s not in segment_tags]
            if missing:
                result.add_warning(f"Missing optional segments: {', '.join(missing)}")

        # Validate ISA segment structure (minimum 106 characters)
        for segment in segments:
            if segment.startswith("ISA"):
                self._validate_isa_structure(segment, result)
                break

        # Validate ST/SE control numbers match
        st_control = None
        se_control = None
        for segment in segments:
            if segment.startswith("ST*"):
                parts = segment.split("*")
                st_control = parts[2] if len(parts) > 2 else None
            elif segment.startswith("SE*"):
                parts = segment.split("*")
                se_control = parts[2] if len(parts) > 2 else None

        if st_control and se_control and st_control != se_control:
            result.add_error(f"ST/SE control number mismatch: {st_control} vs {se_control}")
            result.is_valid = False

        # Check for at least one business segment
        business_segments = {"PO1", "IT1", "SN1", "BAK", "BEG", "BIG", "BSN"}
        if not any(tag in business_segments for tag in segment_tags):
            result.add_warning("No business data segments found")

        result.is_valid = len(result.errors) == 0
        return result

    def validate_edifact(self, edi_content: str, strict: bool = False) -> ValidationResult:
        """Validate an EDIFACT EDI document."""
        result = ValidationResult(is_valid=True, standard="UN/EDIFACT")

        if not edi_content.strip().startswith("UNB"):
            result.add_error("Missing UNB segment at beginning of document")
            result.is_valid = False
            return result

        segments = [seg.strip() for seg in edi_content.split("'") if seg.strip()]
        segment_tags = [seg.split("+")[0] for seg in segments]

        for required_tag in ["UNB", "UNH", "UNT", "UNZ"]:
            if required_tag not in segment_tags:
                result.add_error(f"{required_tag} segment not found")
                result.is_valid = False

        # Get message type from UNH segment
        for segment in segments:
            if segment.startswith("UNH"):
                parts = segment.split("+")
                if len(parts) >= 3:
                    result.message_type = parts[2].split(":")[0]
                    break

        # Warn about missing message-type-specific segments
        if result.message_type in self.EDIFACT_REQUIRED_SEGMENTS:
            missing = [s for s in self.EDIFACT_REQUIRED_SEGMENTS[result.message_type]
                       if s not in segment_tags]
            if missing:
                result.add_warning(f"Missing optional segments: {', '.join(missing)}")

        # Validate UNB structure
        for segment in segments:
            if segment.startswith("UNB"):
                if len(segment.split("+")) < 5:
                    result.add_error("Invalid UNB segment structure")
                break

        # Check for business segments
        business_segments = {"BGM", "DTM", "NAD", "LIN", "QTY", "MOA"}
        if not any(tag in business_segments for tag in segment_tags):
            result.add_warning("No business data segments found")

        result.is_valid = len(result.errors) == 0
        return result

    def _validate_isa_structure(self, segment: str, result: ValidationResult) -> None:
        """Validate ISA segment structure (106 chars minimum)."""
        if len(segment) < 106:
            result.add_error("ISA segment is too short (must be 106+ characters)")

    def validate_segment(self, segment: str, expected_elements: int,
                         separator: str = "*") -> bool:
        """Validate a segment has expected number of elements."""
        return segment.count(separator) + 1 >= expected_elements

    def validate_field_format(self, field_value: str, field_type: str) -> bool:
        """Validate field format based on type."""
        if field_type == "date":
            if len(field_value) != 6:
                return False
            try:
                int(field_value)
                return True
            except ValueError:
                return False
        elif field_type == "numeric":
            try:
                float(field_value)
                return True
            except ValueError:
                return False
        elif field_type == "alphanumeric":
            return len(field_value) > 0
        return True
