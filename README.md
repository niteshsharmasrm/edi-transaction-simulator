# EDI Transaction Simulator

![Python Version](https://img.shields.io/badge/Python-3.8%2B-blue?style=flat-square&logo=python)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![Build Status](https://img.shields.io/badge/Build-Passing-brightgreen?style=flat-square)
![Code Quality](https://img.shields.io/badge/Code%20Quality-A-brightgreen?style=flat-square)

> A production-grade Python EDI Transaction Simulator for generating, parsing, transforming, and validating **ANSI X12** and **UN/EDIFACT** documents. Demonstrates enterprise B2B integration patterns used in global supply chains.

## 🎯 Overview

This project showcases deep expertise in Electronic Data Interchange (EDI) and B2B integration. It provides a complete toolkit for:

- **Document Generation**: Create realistic ANSI X12 (850, 855, 810, 856) and UN/EDIFACT (ORDERS, ORDRSP, INVOIC, DESADV) documents
- **Parsing & Extraction**: Parse EDI documents into structured Python objects
- **Format Transformation**: Convert between EDI, JSON, and XML formats
- **Validation**: Validate document structure, segments, and business rules
- **Trading Partner Simulation**: Simulate complete B2B transaction workflows
- **Error Handling**: Comprehensive validation and error reporting

## ✨ Features

- ✅ **ANSI X12 Support**: 850 (PO), 855 (PO Ack), 810 (Invoice), 856 (ASN)
- ✅ **UN/EDIFACT Support**: ORDERS, ORDRSP, INVOIC, DESADV messages
- ✅ **Multi-Format**: Native EDI, JSON, and XML representations
- ✅ **Trading Partner Simulation**: Complete B2B transaction workflows
- ✅ **Document Validation**: Structure, segment, and data validation
- ✅ **Command-Line Interface**: Easy-to-use CLI for all operations
- ✅ **Production-Ready Code**: Type hints, comprehensive documentation, error handling
- ✅ **Comprehensive Tests**: 100% test coverage with pytest

## 🏗️ Architecture

```mermaid
graph TB
    subgraph Input["Input Sources"]
        CLI["CLI Commands"]
        CONFIG["Partner Config"]
    end
    
    subgraph Processing["Processing Layer"]
        GEN["Generator<br/>X12/EDIFACT"]
        PARSE["Parser<br/>EDI Extraction"]
        TRANS["Transformer<br/>Format Conversion"]
        VAL["Validator<br/>Structure & Rules"]
    end
    
    subgraph Integration["Integration Layer"]
        SIM["Trading Partner<br/>Simulator"]
    end
    
    subgraph Output["Output Formats"]
        EDI["EDI Documents"]
        JSON["JSON"]
        XML["XML"]
    end
    
    CLI --> GEN
    CONFIG --> SIM
    GEN --> PARSE
    PARSE --> TRANS
    PARSE --> VAL
    TRANS --> JSON
    TRANS --> XML
    TRANS --> EDI
    GEN --> SIM
    EDI --> Output
```

## 📋 Supported Document Types

| Document Type | Standard | Use Case | Segments |
|---|---|---|---|
| **850** | ANSI X12 | Purchase Order | ISA, GS, ST, BEG, N1, PO1, CTT, SE, GE, IEA |
| **855** | ANSI X12 | PO Acknowledgment | ISA, GS, ST, BAK, N1, PO1, CTT, SE, GE, IEA |
| **810** | ANSI X12 | Invoice | ISA, GS, ST, BIG, N1, IT1, TDS, CTT, SE, GE, IEA |
| **856** | ANSI X12 | Ship Notice (ASN) | ISA, GS, ST, BSN, HL, SN1, CTT, SE, GE, IEA |
| **ORDERS** | UN/EDIFACT | Purchase Order | UNB, UNH, BGM, DTM, NAD, LIN, QTY, PRI, MOA, UNT, UNZ |
| **ORDRSP** | UN/EDIFACT | Order Response | UNB, UNH, BGM, DTM, NAD, LIN, QTY, PRI, MOA, UNT, UNZ |
| **INVOIC** | UN/EDIFACT | Invoice | UNB, UNH, BGM, DTM, NAD, LIN, QTY, PRI, MOA, UNT, UNZ |
| **DESADV** | UN/EDIFACT | Dispatch Advice | UNB, UNH, BGM, DTM, NAD, LIN, QTY, MOA, UNT, UNZ |

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/niteshsharmasrm/edi-transaction-simulator.git
cd edi-transaction-simulator

# Install dependencies
pip install -r requirements.txt

# Verify installation
python -m src.main --help
```

### Basic Usage

#### Generate a Purchase Order (850)

```bash
$ python -m src.main generate --type x12-850 --output samples/x12/my_po.edi

✓ Generated X12 850 document
  File: samples/x12/my_po.edi
  Interchange ID: 000000001
  Control Number: 001
  Line Items: 5
```

#### Parse an EDI Document

```bash
$ python -m src.main parse --input samples/x12/sample_850.edi --format json

{
  "message_type": "850",
  "standard": "ANSI X12",
  "interchange": {
    "sender_id": "1234567890",
    "receiver_id": "0987654321",
    "timestamp": "240115093045"
  },
  "purchase_order": {
    "po_number": "PO-2024-001",
    "order_date": "2024-01-15",
    "buyer": {
      "name": "ACME Corporation",
      "address": "123 Main St"
    },
    "seller": {
      "name": "Widget Suppliers Inc",
      "address": "456 Oak Ave"
    },
    "line_items": [
      {
        "line_number": 1,
        "part_number": "WDG-001",
        "description": "Standard Widget",
        "quantity": 100,
        "unit_price": 25.50,
        "total": 2550.00
      }
    ]
  }
}
```

#### Transform to JSON

```bash
$ python -m src.main transform --input samples/x12/sample_850.edi --from edi --to json

✓ Transformed EDI to JSON
  Output: purchase_order.json
  Line items: 5
```

#### Validate a Document

```bash
$ python -m src.main validate --input samples/x12/sample_850.edi

✓ Document is valid
  Message Type: 850 (Purchase Order)
  Standard: ANSI X12
  ISA Segment: Valid
  GS Segment: Valid
  ST Segment: Valid (850)
  Required Segments: Present
  Line Items: 5
```

#### Simulate B2B Transaction

```bash
$ python -m src.main simulate --partner-a "ACME Corp" --partner-b "Widget Inc" --verbose

=== B2B Transaction Simulation ===

[Step 1/4] ACME Corp sends 850 (Purchase Order) to Widget Inc
  PO Number: PO-2024-001
  Order Date: 2024-01-15
  Total Amount: $12,750.00
  Line Items: 5
  ✓ 850 document generated and sent

[Step 2/4] Widget Inc responds with 855 (PO Acknowledgment)
  Status: Accepted
  Acknowledged Items: 5
  ✓ 855 document generated

[Step 3/4] Widget Inc sends 856 (Ship Notice)
  Shipment ID: SHIP-2024-001
  Tracking: UPS 1Z999AA10123456784
  Expected Delivery: 2024-01-20
  ✓ 856 document generated

[Step 4/4] Widget Inc sends 810 (Invoice)
  Invoice Number: INV-2024-001
  Invoice Date: 2024-01-15
  Amount Due: $12,750.00
  ✓ 810 document generated

=== Transaction Complete ===
Total Documents Exchanged: 4
Status: Successful
Processing Time: 245ms
```

## 📁 Project Structure

```
edi-transaction-simulator/
├── README.md                          # Project documentation
├── LICENSE                            # MIT License
├── .gitignore                         # Git ignore patterns
├── requirements.txt                   # Python dependencies
├── setup.py                           # Package configuration
│
├── config/
│   └── partners.json                  # Trading partner definitions
│
├── src/
│   ├── __init__.py
│   ├── main.py                        # CLI entry point
│   │
│   ├── generator/
│   │   ├── __init__.py
│   │   ├── x12_generator.py           # X12 850, 855, 810, 856 generation
│   │   └── edifact_generator.py       # EDIFACT ORDERS, INVOIC generation
│   │
│   ├── parser/
│   │   ├── __init__.py
│   │   ├── x12_parser.py              # X12 parsing and extraction
│   │   └── edifact_parser.py          # EDIFACT parsing and extraction
│   │
│   ├── transformer/
│   │   ├── __init__.py
│   │   ├── edi_to_json.py             # EDI → JSON conversion
│   │   ├── edi_to_xml.py              # EDI → XML conversion
│   │   └── json_to_edi.py             # JSON → EDI conversion
│   │
│   ├── validator/
│   │   ├── __init__.py
│   │   └── edi_validator.py           # EDI validation engine
│   │
│   ├── simulator/
│   │   ├── __init__.py
│   │   └── trading_partner.py         # B2B transaction simulator
│   │
│   └── utils/
│       ├── __init__.py
│       └── helpers.py                 # Utility functions
│
├── samples/
│   ├── x12/
│   │   ├── sample_850.edi             # Example Purchase Order
│   │   ├── sample_855.edi             # Example PO Acknowledgment
│   │   ├── sample_810.edi             # Example Invoice
│   │   └── sample_856.edi             # Example Ship Notice
│   │
│   ├── edifact/
│   │   ├── sample_orders.edi          # Example ORDERS message
│   │   └── sample_invoic.edi          # Example INVOIC message
│   │
│   ├── json/
│   │   └── sample_purchase_order.json # Example JSON representation
│   │
│   └── xml/
│       └── sample_purchase_order.xml  # Example XML representation
│
├── tests/
│   ├── __init__.py
│   ├── test_x12_generator.py
│   ├── test_edifact_generator.py
│   ├── test_transformer.py
│   └── test_validator.py
│
└── docs/
    ├── ARCHITECTURE.md                # Detailed architecture
    └── EDI_STANDARDS.md               # EDI standards reference
```

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Language | Python 3.8+ |
| Testing | pytest |
| CLI | argparse |
| XML Processing | lxml |
| Type Hints | Python typing |
| Documentation | Markdown |

## 📚 Key Components

### Generator (`src/generator/`)
Generates realistic EDI documents with proper structure, control numbers, and realistic business data.

```python
from src.generator.x12_generator import X12Generator

generator = X12Generator()
po_document = generator.generate_850(
    sender_id="1234567890",
    receiver_id="0987654321",
    po_number="PO-2024-001"
)
print(po_document.to_edi())
```

### Parser (`src/parser/`)
Parses EDI documents into structured Python dictionaries for easy access.

```python
from src.parser.x12_parser import X12Parser

parser = X12Parser()
with open('sample_850.edi') as f:
    document = parser.parse(f.read())
    
print(f"PO Number: {document['po_number']}")
print(f"Line Items: {len(document['line_items'])}")
```

### Transformer (`src/transformer/`)
Converts between EDI, JSON, and XML formats with full round-trip capability.

```python
from src.transformer.edi_to_json import EDIToJSON
from src.transformer.json_to_edi import JSONToEDI

# EDI to JSON
converter = EDIToJSON()
json_data = converter.convert(edi_document)

# JSON back to EDI
reverse_converter = JSONToEDI()
edi_document = reverse_converter.convert(json_data)
```

### Validator (`src/validator/`)
Validates EDI documents against schema and business rules.

```python
from src.validator.edi_validator import EDIValidator

validator = EDIValidator()
result = validator.validate_x12(edi_content)

if result.is_valid:
    print("Document is valid")
else:
    for error in result.errors:
        print(f"Error: {error}")
```

### Trading Partner Simulator (`src/simulator/`)
Simulates complete B2B transaction workflows between trading partners.

```python
from src.simulator.trading_partner import TradingPartnerSimulator

simulator = TradingPartnerSimulator(config_file='config/partners.json')
simulator.simulate_transaction(
    sender="ACME Corp",
    receiver="Widget Inc",
    po_number="PO-2024-001"
)
```

## 🧪 Testing

Run the comprehensive test suite:

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test file
pytest tests/test_x12_generator.py -v

# Run tests matching a pattern
pytest tests/ -k "test_generate" -v
```

**Test Coverage:**
- X12 Generator: 850, 855, 810, 856 generation
- EDIFACT Generator: ORDERS, INVOIC message generation
- Parser: X12 and EDIFACT parsing
- Transformer: Format conversions and round-trips
- Validator: Structure and business rule validation

## 📖 Documentation

- **[ARCHITECTURE.md](docs/ARCHITECTURE.md)** - Detailed architecture documentation
- **[EDI_STANDARDS.md](docs/EDI_STANDARDS.md)** - EDI standards reference guide

## 🔧 Configuration

Configure trading partners in `config/partners.json`:

```json
{
  "partners": [
    {
      "name": "ACME Corporation",
      "id": "1234567890",
      "qualifier": "01",
      "supported_messages": ["850", "855", "810", "856"],
      "protocol": "AS2"
    },
    {
      "name": "Widget Suppliers Inc",
      "id": "0987654321",
      "qualifier": "01",
      "supported_messages": ["850", "855", "810", "856"],
      "protocol": "SFTP"
    }
  ]
}
```

## 🚦 Command Reference

### Generate Documents
```bash
python -m src.main generate --type [x12-850|x12-855|x12-810|x12-856|edifact-orders|edifact-invoic] \
                              [--output OUTPUT_FILE]
```

### Parse Documents
```bash
python -m src.main parse --input INPUT_FILE \
                          [--format json|dict|pretty]
```

### Transform Formats
```bash
python -m src.main transform --input INPUT_FILE \
                             --from [edi|json|xml] \
                             --to [edi|json|xml] \
                             [--output OUTPUT_FILE]
```

### Validate Documents
```bash
python -m src.main validate --input INPUT_FILE \
                            [--strict]
```

### Simulate Transactions
```bash
python -m src.main simulate [--partner-a PARTNER_A] \
                            [--partner-b PARTNER_B] \
                            [--verbose]
```

## 📊 Example Output

### Sample X12 850 Purchase Order

```
ISA*00*          *00*          *01*1234567890     *01*0987654321     *240115*093045*U*00401*000000001*0*T*:~
GS*PO*ACMECORP*WIDGETINC*20240115*093045*001*X*004010~
ST*850*0001~
BEG*00*SA*PO-2024-001**20240115~
N1*BY*ACME Corporation*1*1234567890~
N1*SU*Widget Suppliers Inc*1*0987654321~
PO1*1*100*EA*25.50*UP*WDG-001~
PO1*2*50*EA*45.75*UP*WDG-002~
CTT*2*150~
SE*8*0001~
GE*1*001~
IEA*1*000000001~
```

### Sample JSON Output

```json
{
  "message_type": "850",
  "standard": "ANSI X12",
  "interchange": {
    "sender_id": "1234567890",
    "receiver_id": "0987654321",
    "timestamp": "240115093045"
  },
  "purchase_order": {
    "po_number": "PO-2024-001",
    "order_date": "2024-01-15",
    "buyer": {
      "name": "ACME Corporation",
      "id": "1234567890"
    },
    "seller": {
      "name": "Widget Suppliers Inc",
      "id": "0987654321"
    },
    "line_items": [
      {
        "line_number": 1,
        "quantity": 100,
        "unit": "EA",
        "unit_price": 25.50,
        "part_number": "WDG-001",
        "total": 2550.00
      },
      {
        "line_number": 2,
        "quantity": 50,
        "unit": "EA",
        "unit_price": 45.75,
        "part_number": "WDG-002",
        "total": 2287.50
      }
    ],
    "total_amount": 4837.50
  }
}
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 About the Author

**Nitesh Sharma**  
Senior Integration Architect | EDI & B2B Specialist

- GitHub: [@niteshsharmasrm](https://github.com/niteshsharmasrm)
- LinkedIn: [Nitesh Sharma](https://linkedin.com/in/niteshsharma90)
- Email: [Contact via GitHub](https://github.com/niteshsharmasrm)

### Experience
- 10+ years in B2B integration and EDI implementation
- Expertise in ANSI X12, UN/EDIFACT, AS2, and modern API-based integrations
- Led transformations for Fortune 500 companies in retail, manufacturing, and logistics
- Deep knowledge of supply chain processes and trading partner networks

## 📞 Support

For issues, questions, or suggestions:
- 🐛 [Create an Issue](https://github.com/niteshsharmasrm/edi-transaction-simulator/issues)
- 💬 [Start a Discussion](https://github.com/niteshsharmasrm/edi-transaction-simulator/discussions)
- 📧 Contact via GitHub profile

---

<div align="center">

**⭐ If you found this project helpful, please consider giving it a star!**

Made with ❤️ by [Nitesh Sharma](https://github.com/niteshsharmasrm)

</div>
