"""Utility helper functions for EDI processing."""

import datetime
import json
import random
import string
from typing import Any, Dict, List, Optional


def get_current_datetime() -> str:
    """Get current datetime in YYMMDDHHMMSS format."""
    now = datetime.datetime.now()
    return now.strftime("%y%m%d%H%M%S")


def get_current_date() -> str:
    """Get current date in YYMMDD format."""
    now = datetime.datetime.now()
    return now.strftime("%y%m%d")


def get_current_time() -> str:
    """Get current time in HHMM format."""
    now = datetime.datetime.now()
    return now.strftime("%H%M")


def generate_control_number(length: int = 9) -> str:
    """Generate a random control number."""
    return str(random.randint(10 ** (length - 1), 10 ** length - 1))


def generate_reference_number(prefix: str = "", length: int = 8) -> str:
    """Generate a reference number with optional prefix."""
    suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))
    return f"{prefix}{suffix}" if prefix else suffix


def pad_field(value: str, length: int, padchar: str = " ") -> str:
    """Pad a field to a specific length."""
    if len(value) > length:
        return value[:length]
    return value.ljust(length, padchar)


def format_currency(amount: float) -> str:
    """Format currency value as string (cents)."""
    return str(int(amount * 100))


def parse_currency(value: str) -> float:
    """Parse currency string (cents) to float."""
    try:
        return float(value) / 100
    except (ValueError, ZeroDivisionError):
        return 0.0


def parse_x12_date(date_str: str) -> Optional[str]:
    """Parse X12 YYMMDD format to ISO format (YYYY-MM-DD)."""
    if not date_str or len(date_str) != 6:
        return None
    try:
        year = int(date_str[:2])
        # Assume 2000s for dates after 2024, otherwise 1900s or 2000s
        year = 2000 + year if year < 50 else 1900 + year
        month = int(date_str[2:4])
        day = int(date_str[4:6])
        return f"{year:04d}-{month:02d}-{day:02d}"
    except (ValueError, IndexError):
        return None


def format_to_x12_date(date_str: str) -> Optional[str]:
    """Convert ISO date (YYYY-MM-DD) to X12 YYMMDD format."""
    if not date_str or len(date_str) != 10:
        return None
    try:
        year = int(date_str[:4])
        month = int(date_str[5:7])
        day = int(date_str[8:10])
        return f"{year % 100:02d}{month:02d}{day:02d}"
    except (ValueError, IndexError):
        return None


def dict_to_json(data: Dict[str, Any], pretty: bool = True) -> str:
    """Convert dictionary to JSON string."""
    if pretty:
        return json.dumps(data, indent=2, ensure_ascii=False)
    return json.dumps(data, ensure_ascii=False)


def json_to_dict(json_str: str) -> Dict[str, Any]:
    """Convert JSON string to dictionary."""
    return json.loads(json_str)


def calculate_checksum(data: str) -> str:
    """Calculate simple checksum for data validation."""
    total = sum(ord(c) for c in data)
    return str(total % 256).zfill(3)


def validate_edi_segment_structure(segment: str, expected_elements: int) -> bool:
    """Validate EDI segment has expected number of elements."""
    elements = segment.count("*") + 1
    return elements == expected_elements


def extract_x12_envelope(edi_content: str) -> Dict[str, str]:
    """Extract envelope information from X12 document."""
    lines = edi_content.strip().split("~")
    envelope = {}
    
    for line in lines:
        if line.startswith("ISA"):
            parts = line.split("*")
            if len(parts) >= 10:
                envelope["isa_sender"] = parts[6].strip()
                envelope["isa_receiver"] = parts[8].strip()
                envelope["isa_date"] = parts[9]
                envelope["isa_time"] = parts[10] if len(parts) > 10 else ""
        elif line.startswith("GS"):
            parts = line.split("*")
            if len(parts) >= 6:
                envelope["gs_functional_code"] = parts[1]
                envelope["gs_application_sender"] = parts[2]
                envelope["gs_application_receiver"] = parts[3]
                envelope["gs_date"] = parts[4]
                envelope["gs_time"] = parts[5]
        elif line.startswith("ST"):
            parts = line.split("*")
            if len(parts) >= 3:
                envelope["st_transaction_set_id"] = parts[1]
                envelope["st_control_number"] = parts[2]
    
    return envelope


def extract_edifact_envelope(edi_content: str) -> Dict[str, str]:
    """Extract envelope information from EDIFACT document."""
    lines = edi_content.strip().split("'")
    envelope = {}
    
    for line in lines[:10]:  # Check first 10 segments
        if line.startswith("UNB"):
            parts = line.split("+")
            if len(parts) >= 4:
                envelope["unb_sender"] = parts[2]
                envelope["unb_receiver"] = parts[3]
        elif line.startswith("UNH"):
            parts = line.split("+")
            if len(parts) >= 3:
                envelope["unh_message_ref_number"] = parts[1]
                envelope["unh_message_type"] = parts[2].split(":")[0]
    
    return envelope


class EDIException(Exception):
    """Base exception for EDI processing errors."""
    pass


class EDIValidationError(EDIException):
    """Exception raised for EDI validation errors."""
    pass


class EDIParsingError(EDIException):
    """Exception raised for EDI parsing errors."""
    pass


class EDIGenerationError(EDIException):
    """Exception raised for EDI generation errors."""
    pass


def log_transaction(sender: str, receiver: str, message_type: str, 
                   status: str = "success", details: Optional[Dict] = None) -> None:
    """Log a B2B transaction."""
    timestamp = datetime.datetime.now().isoformat()
    log_data = {
        "timestamp": timestamp,
        "sender": sender,
        "receiver": receiver,
        "message_type": message_type,
        "status": status,
        "details": details or {}
    }
    print(f"[{timestamp}] {sender} → {receiver} | {message_type} | {status}")
    if details:
        print(f"  Details: {json.dumps(details, indent=2)}")
