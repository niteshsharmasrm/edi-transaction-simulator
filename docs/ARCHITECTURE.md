# EDI Transaction Simulator - Architecture

## Overview

The EDI Transaction Simulator is built on a modular, layered architecture designed to handle multiple EDI standards and provide comprehensive B2B integration capabilities.

## Architecture Layers

```
┌─────────────────────────────────────────────────────────────┐
│                     CLI Interface                           │
│                    (argparse)                               │
├─────────────────────────────────────────────────────────────┤
│                 Orchestration Layer                         │
│        (Main entry point, command routing)                  │
├─────────────────────────────────────────────────────────────┤
│              Processing Layer                               │
│  ┌──────────────┬─────────────┬──────────────┬──────────────┐
│  │  Generator   │   Parser    │ Transformer  │  Validator   │
│  │  (EDI from   │ (EDI to     │ (Format      │ (Structure & │
│  │   scratch)   │ structured) │  conversion) │  Business)   │
│  └──────────────┴─────────────┴──────────────┴──────────────┘
├─────────────────────────────────────────────────────────────┤
│              Domain Layer                                   │
│   ┌──────────────────────────────────────────────────────┐  │
│   │  X12 (850, 855, 810, 856)                           │  │
│   │  EDIFACT (ORDERS, ORDRSP, INVOIC, DESADV)          │  │
│   │  Data Structures (LineItem, Party, Document)        │  │
│   └──────────────────────────────────────────────────────┘  │
├─────────────────────────────────────────────────────────────┤
│         Integration Layer                                   │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Trading Partner Simulator                           │  │
│  │  (B2B transaction workflows)                         │  │
│  └──────────────────────────────────────────────────────┘  │
├─────────────────────────────────────────────────────────────┤
│         Utility Layer                                       │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Helpers (Date, Currency, Validation)               │  │
│  │  Exceptions & Error Handling                         │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Module Breakdown

### Generator Module (`src/generator/`)

**Responsibility**: Create authentic EDI documents from scratch

**Components**:
- `X12Generator`: ANSI X12 message generation
  - `generate_850()`: Purchase Order
  - `generate_855()`: PO Acknowledgment
  - `generate_810()`: Invoice
  - `generate_856()`: Ship Notice/ASN

- `EDIFACTGenerator`: UN/EDIFACT message generation
  - `generate_orders()`: Purchase Order
  - `generate_ordrsp()`: Order Response
  - `generate_invoic()`: Invoice
  - `generate_desadv()`: Dispatch Advice

**Key Features**:
- Realistic data generation
- Proper segment structure
- Control number management
- Date/time formatting

### Parser Module (`src/parser/`)

**Responsibility**: Extract structured data from EDI documents

**Components**:
- `X12Parser`: Parse X12 documents
  - Segment extraction
  - ISA/GS/ST envelope parsing
  - Business data extraction
  - Error handling

- `EDIFACTParser`: Parse EDIFACT documents
  - UNB/UNH envelope parsing
  - Line item extraction
  - Monetary amount parsing

**Key Features**:
- Flexible segment extraction
- Hierarchical data structuring
- Type conversion (dates, amounts)

### Transformer Module (`src/transformer/`)

**Responsibility**: Convert between different data formats

**Components**:
- `EDIToJSON`: EDI → JSON conversion
- `EDIToXML`: EDI → XML conversion
- `JSONToEDI`: JSON → X12 850 conversion

**Key Features**:
- Round-trip capability
- Format-agnostic parsing
- Pretty-printing support

### Validator Module (`src/validator/`)

**Responsibility**: Ensure EDI document integrity

**Components**:
- `EDIValidator`: Main validation engine
- `ValidationResult`: Structured validation output

**Validation Checks**:
- Envelope segment presence
- Segment order and structure
- Control number consistency
- Required business segments
- ISA/UNB syntax validation

### Simulator Module (`src/simulator/`)

**Responsibility**: Simulate complete B2B workflows

**Components**:
- `TradingPartnerSimulator`: Orchestrate multi-step transactions

**B2B Transaction Flow**:
1. Partner A sends 850 (Purchase Order)
2. Partner B sends 855 (PO Acknowledgment)
3. Partner B sends 856 (Ship Notice)
4. Partner B sends 810 (Invoice)

**Key Features**:
- Trading partner configuration
- Transaction logging
- Multi-step orchestration
- Export capabilities

### Utility Module (`src/utils/`)

**Responsibility**: Shared helper functions

**Components**:
- Date/time formatting
- Currency handling
- Control number generation
- Exception classes
- Envelope extraction
- Transaction logging

## Data Flow Patterns

### Generation Pattern
```
Parameters → Generator → X12/EDIFACT Document → String Output
```

### Parsing Pattern
```
EDI String → Parser → Dictionary → JSON/XML Output
```

### Transformation Pattern
```
Source Format → Parser → Intermediate → Generator → Target Format
```

### Validation Pattern
```
EDI Document → Validator → Segments Analysis → ValidationResult
                              ↓
                        Error/Warning Collection
```

### Simulation Pattern
```
Config → Simulator → Generate 850 → Generate 855 → Generate 856 → Generate 810
         ↓          ↓              ↓              ↓
    Partners   Transactions   Logging      Exchange Flow
```

## Design Patterns

### 1. Strategy Pattern
Different generators and parsers for X12 vs EDIFACT

### 2. Factory Pattern
Document creation based on type selection

### 3. Builder Pattern
Segment construction with proper formatting

### 4. Pipeline Pattern
Data flows through generator → parser → transformer → validator

### 5. Configuration Pattern
Trading partners loaded from JSON config

## Key Classes & Data Structures

### X12 Domain
```python
@dataclass
class LineItem:
    line_number: int
    quantity: int
    unit: str = "EA"
    unit_price: float
    part_number: str
    description: str

@dataclass
class Party:
    name: str
    id: str
    address: Optional[str]
    city: Optional[str]
    state: Optional[str]
    zip_code: Optional[str]
```

### EDIFACT Domain
```python
@dataclass
class EDIFACTLineItem:
    line_number: int
    part_number: str
    description: str
    quantity: int
    unit: str = "EA"
    unit_price: float
```

### Validation
```python
@dataclass
class ValidationResult:
    is_valid: bool
    message_type: str
    standard: str
    errors: List[str]
    warnings: List[str]
```

## Extension Points

### Adding a New Document Type
1. Add generator method in X12Generator or EDIFACTGenerator
2. Add parser logic in X12Parser or EDIFACTParser
3. Add validation rules in EDIValidator
4. Add CLI command handler in main.py

### Adding a New EDI Standard
1. Create new generator class inheriting from base
2. Create new parser class
3. Create new validator methods
4. Register in CLI

### Custom Trading Workflows
1. Extend TradingPartnerSimulator
2. Override transaction methods
3. Implement custom business logic

## Error Handling

```python
try:
    # EDI Processing
except EDIValidationError:
    # Handle validation failures
except EDIParsingError:
    # Handle parsing failures
except EDIGenerationError:
    # Handle generation failures
except EDIException:
    # Handle generic EDI errors
```

## Performance Considerations

- **Document Generation**: O(n) where n = number of line items
- **Document Parsing**: O(n) single pass through segments
- **Validation**: O(n) segment inspection
- **Transformation**: O(n) recursive dictionary traversal

## Configuration Management

```
config/
└── partners.json
    ├── name
    ├── id
    ├── qualifier
    ├── supported_messages
    ├── protocol
    └── contact/address
```

## Testing Strategy

- Unit tests for each module
- Integration tests for workflows
- Validation tests for error cases
- Performance tests for large documents

## Future Enhancements

1. **AS2 Protocol Support**: Direct EDI transmission
2. **Database Integration**: Store transactions
3. **API Layer**: REST endpoints for EDI operations
4. **Async Processing**: Handle large-scale operations
5. **Real-time Monitoring**: Dashboard & analytics
6. **Advanced Routing**: Complex trading partner networks
