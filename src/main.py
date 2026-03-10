"""Command-line interface for EDI Transaction Simulator."""

import argparse
import sys
import json
from pathlib import Path

from src.generator.x12_generator import X12Generator
from src.generator.edifact_generator import EDIFACTGenerator
from src.parser.x12_parser import X12Parser
from src.parser.edifact_parser import EDIFACTParser
from src.transformer.edi_to_json import EDIToJSON
from src.transformer.edi_to_xml import EDIToXML
from src.transformer.json_to_edi import JSONToEDI
from src.validator.edi_validator import EDIValidator
from src.simulator.trading_partner import TradingPartnerSimulator


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="EDI Transaction Simulator - Generate, parse, transform, and validate EDI documents",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m src.main generate --type x12-850 --output sample_po.edi
  python -m src.main parse --input sample_po.edi --format json
  python -m src.main transform --input sample_po.edi --from edi --to json
  python -m src.main validate --input sample_po.edi
  python -m src.main simulate --partner-a "ACME Corp" --partner-b "Widget Inc" --verbose
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")
    
    # Generate command
    generate_parser = subparsers.add_parser("generate", help="Generate EDI documents")
    generate_parser.add_argument(
        "--type",
        choices=["x12-850", "x12-855", "x12-810", "x12-856", "edifact-orders", "edifact-invoic"],
        required=True,
        help="Type of EDI document to generate"
    )
    generate_parser.add_argument("--output", default="output.edi", help="Output file")
    
    # Parse command
    parse_parser = subparsers.add_parser("parse", help="Parse EDI documents")
    parse_parser.add_argument("--input", required=True, help="Input EDI file")
    parse_parser.add_argument(
        "--format",
        choices=["json", "dict", "pretty"],
        default="json",
        help="Output format"
    )
    
    # Transform command
    transform_parser = subparsers.add_parser("transform", help="Transform between formats")
    transform_parser.add_argument("--input", required=True, help="Input file")
    transform_parser.add_argument(
        "--from",
        choices=["edi", "json", "xml"],
        required=True,
        help="Source format"
    )
    transform_parser.add_argument(
        "--to",
        choices=["edi", "json", "xml"],
        required=True,
        help="Target format"
    )
    transform_parser.add_argument("--output", help="Output file")
    
    # Validate command
    validate_parser = subparsers.add_parser("validate", help="Validate EDI documents")
    validate_parser.add_argument("--input", required=True, help="Input EDI file")
    validate_parser.add_argument("--strict", action="store_true", help="Strict validation")
    
    # Simulate command
    simulate_parser = subparsers.add_parser("simulate", help="Simulate B2B transactions")
    simulate_parser.add_argument("--partner-a", default="ACME Corp", help="Partner A name")
    simulate_parser.add_argument("--partner-b", default="Widget Inc", help="Partner B name")
    simulate_parser.add_argument("--verbose", action="store_true", help="Verbose output")
    simulate_parser.add_argument("--config", help="Partners config file")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        if args.command == "generate":
            handle_generate(args)
        elif args.command == "parse":
            handle_parse(args)
        elif args.command == "transform":
            handle_transform(args)
        elif args.command == "validate":
            handle_validate(args)
        elif args.command == "simulate":
            handle_simulate(args)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def handle_generate(args):
    """Handle generate command."""
    doc_type = args.type
    output = args.output
    
    if doc_type.startswith("x12"):
        gen = X12Generator()
        if doc_type == "x12-850":
            edi = gen.generate_850("1234567890", "0987654321", "PO-2024-001")
        elif doc_type == "x12-855":
            edi = gen.generate_855("0987654321", "1234567890", "PO-2024-001")
        elif doc_type == "x12-810":
            edi = gen.generate_810("0987654321", "1234567890", "INV-2024-001")
        elif doc_type == "x12-856":
            edi = gen.generate_856("0987654321", "1234567890", "SHIP-2024-001")
    else:
        gen = EDIFACTGenerator()
        if doc_type == "edifact-orders":
            edi = gen.generate_orders("1234567890", "0987654321", "PO-2024-001")
        elif doc_type == "edifact-invoic":
            edi = gen.generate_invoic("0987654321", "1234567890", "INV-2024-001")
    
    with open(output, 'w') as f:
        f.write(edi)
    
    print(f"✓ Generated {doc_type} document")
    print(f"  File: {output}")


def handle_parse(args):
    """Handle parse command."""
    input_file = args.input
    format_type = args.format
    
    with open(input_file, 'r') as f:
        content = f.read()
    
    if content.strip().startswith("ISA"):
        parser = X12Parser()
        parsed = parser.parse(content)
    elif content.strip().startswith("UNB"):
        parser = EDIFACTParser()
        parsed = parser.parse(content)
    else:
        print("Unknown EDI format")
        return
    
    if format_type == "json":
        print(json.dumps(parsed, indent=2))
    elif format_type == "pretty":
        print(json.dumps(parsed, indent=2))
    else:
        print(parsed)


def handle_transform(args):
    """Handle transform command."""
    input_file = args.input
    source_format = getattr(args, 'from')
    target_format = args.to
    output_file = args.output
    
    with open(input_file, 'r') as f:
        content = f.read()
    
    if source_format == "edi" and target_format == "json":
        converter = EDIToJSON()
        output = converter.convert(content)
    elif source_format == "edi" and target_format == "xml":
        converter = EDIToXML()
        output = converter.convert(content)
    elif source_format == "json" and target_format == "edi":
        json_data = json.loads(content)
        converter = JSONToEDI()
        output = converter.convert_to_x12_850(json_data)
    else:
        print(f"Transformation from {source_format} to {target_format} not supported")
        return
    
    if output_file:
        with open(output_file, 'w') as f:
            f.write(output)
        print(f"✓ Transformed {input_file}")
        print(f"  Output: {output_file}")
    else:
        print(output)


def handle_validate(args):
    """Handle validate command."""
    input_file = args.input
    strict = args.strict
    
    with open(input_file, 'r') as f:
        content = f.read()
    
    validator = EDIValidator()
    
    if content.strip().startswith("ISA"):
        result = validator.validate_x12(content, strict)
    elif content.strip().startswith("UNB"):
        result = validator.validate_edifact(content, strict)
    else:
        print("Unknown EDI format")
        return
    
    if result.is_valid:
        print(f"✓ Document is valid")
    else:
        print(f"✗ Document validation failed")
    
    print(f"  Message Type: {result.message_type}")
    print(f"  Standard: {result.standard}")
    
    if result.errors:
        print(f"  Errors:")
        for error in result.errors:
            print(f"    - {error}")
    
    if result.warnings:
        print(f"  Warnings:")
        for warning in result.warnings:
            print(f"    - {warning}")


def handle_simulate(args):
    """Handle simulate command."""
    partner_a = args.partner_a
    partner_b = args.partner_b
    verbose = args.verbose
    config_file = args.config
    
    simulator = TradingPartnerSimulator(config_file)
    simulator.simulate_transaction(partner_a, partner_b, verbose=verbose)


if __name__ == "__main__":
    main()
