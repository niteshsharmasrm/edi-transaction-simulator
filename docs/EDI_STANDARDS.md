# EDI Standards Reference

## ANSI X12

### Document Types Supported

| Transaction Set | Name | Description |
|---|---|---|
| 850 | Purchase Order | Buyer sends to seller to order goods/services |
| 855 | PO Acknowledgment | Seller confirms receipt and acceptance of PO |
| 810 | Invoice | Seller sends billing information to buyer |
| 856 | ASN (Ship Notice) | Seller notifies buyer of pending shipment |

### Key X12 Segments

#### Envelope Segments
| Segment | Name | Purpose |
|---|---|---|
| ISA | Interchange Control Header | Outer envelope - identifies sender/receiver |
| GS | Functional Group Header | Groups related transaction sets |
| ST | Transaction Set Header | Identifies specific transaction type |
| SE | Transaction Set Trailer | Ends transaction set |
| GE | Functional Group Trailer | Ends functional group |
| IEA | Interchange Control Trailer | Ends interchange |

#### 850 Purchase Order Segments
| Segment | Name | Purpose |
|---|---|---|
| BEG | Beginning Segment for PO | PO number, date, type |
| N1 | Name | Party identification (buyer, seller, ship-to) |
| N3 | Address Information | Street address |
| N4 | Geographic Location | City, state, zip, country |
| PO1 | Purchase Order Line Item | Item details, quantity, price |
| PID | Product/Item Description | Text description |
| CTT | Transaction Totals | Line item count |

#### 855 PO Acknowledgment Segments
| Segment | Name | Purpose |
|---|---|---|
| BAK | Beginning Segment for PO Ack | References original PO |
| ACK | Line Item Acknowledgment | Accept/reject per line item |

#### 810 Invoice Segments
| Segment | Name | Purpose |
|---|---|---|
| BIG | Beginning Segment for Invoice | Invoice number, date, PO reference |
| IT1 | Invoice Line Item | Billed items with quantities and prices |
| TDS | Total Monetary Value Summary | Total invoice amount |

#### 856 ASN Segments
| Segment | Name | Purpose |
|---|---|---|
| BSN | Beginning Segment for Ship Notice | Shipment ID, date |
| HL | Hierarchical Level | Shipment > Order > Item hierarchy |
| TD1 | Carrier Details | Package count, weight |
| TD5 | Carrier Details (Routing) | Carrier name, method |
| LIN | Item Identification | Product identification |
| SN1 | Item Detail (Shipment) | Shipped quantity |

### X12 Delimiters
| Delimiter | Character | Purpose |
|---|---|---|
| Element Separator | `*` | Separates data elements within a segment |
| Sub-element Separator | `:` | Separates component data elements |
| Segment Terminator | `~` | Marks end of a segment |

---

## UN/EDIFACT

### Message Types Supported

| Message | Name | Description |
|---|---|---|
| ORDERS | Purchase Order | Buyer sends order to seller |
| ORDRSP | Order Response | Seller responds to purchase order |
| INVOIC | Invoice | Seller sends invoice to buyer |
| DESADV | Despatch Advice | Seller notifies shipment details |

### Key EDIFACT Segments

| Segment | Name | Purpose |
|---|---|---|
| UNB | Interchange Header | Outer envelope |
| UNH | Message Header | Message type identification |
| BGM | Beginning of Message | Document number and function |
| DTM | Date/Time/Period | Dates and times |
| NAD | Name and Address | Party identification |
| LIN | Line Item | Product line details |
| QTY | Quantity | Quantities |
| PRI | Price Details | Unit prices |
| MOA | Monetary Amount | Amounts |
| UNS | Section Control | Separates header from summary |
| UNT | Message Trailer | Ends message |
| UNZ | Interchange Trailer | Ends interchange |

### EDIFACT Delimiters
| Delimiter | Character | Purpose |
|---|---|---|
| Component Separator | `:` | Separates components within a data element |
| Data Element Separator | `+` | Separates data elements within a segment |
| Segment Terminator | `'` | Marks end of a segment |

---

## Common Qualifier Codes

### Entity Identifier Codes (N1 Segment)
| Code | Meaning |
|---|---|
| BY | Buyer |
| SE | Seller |
| ST | Ship To |
| RE | Remit To |
| BT | Bill To |

### Acknowledgment Type Codes (ACK Segment)
| Code | Meaning |
|---|---|
| IA | Item Accepted |
| IR | Item Rejected |
| IC | Item Accepted with Changes |
| IQ | Item Accepted, Quantity Changed |

---

*Reference: ANSI ASC X12 Standards, UN/EDIFACT D.96A*
