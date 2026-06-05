# Requirements Specification

## 1. Problem Statement

Bank statements contain cryptic transaction descriptions that are difficult to:
- Categorize for budgeting
- Understand who the beneficiary is
- Aggregate for financial analysis

**Example problematic descriptions**:
- `DTR:Pago_electronico_de_tarjet` → Credit card payment
- `SINPE MOVIL Fabio_pintura_port` → Payment to Fabio for painting work
- `INS660270MARIROLGAR` → Insurance payment

## 2. Functional Requirements

### 2.1 Core Features

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-01 | Process CSV bank statements | Must Have |
| FR-02 | Auto-detect bank format | Should Have |
| FR-03 | Categorize transactions using LLM | Must Have |
| FR-04 | Extract clean description | Must Have |
| FR-05 | Extract beneficiary name | Must Have |
| FR-06 | Output categorized CSV | Must Have |
| FR-07 | Support project-specific category YAML | Must Have |
| FR-08 | CLI interface with typer | Must Have |

### 2.2 Configuration

| ID | Requirement | Priority |
|----|-------------|----------|
| CFG-01 | YAML file for categories | Must Have |
| CFG-02 | Auto-detect YAML near input file | Should Have |
| CFG-03 | Explicit `--config` flag | Must Have |
| CFG-04 | Default categories fallback | Should Have |

### 2.3 Bank Support

| ID | Bank/Format | Priority |
|----|-------------|----------|
| BNK-01 | Costa Rica BCR (USD/Colones) | Must Have |
| BNK-02 | DKB Germany | Nice to Have |

## 3. Non-Functional Requirements

| ID | Requirement |
|----|-------------|
| NFR-01 | Use UV package manager |
| NFR-02 | Python 3.11+ |
| NFR-03 | BAML for LLM orchestration |
| NFR-04 | Default to Claude Haiku (economical) |
| NFR-05 | Configurable LLM model |

## 4. Use Cases

### UC-01: Process Single Statement

**Actor**: User (Orlando)
**Precondition**: Has bank statement CSV
**Steps**:
1. User runs: `uv run python -m app.main process statement.csv -o output.csv`
2. System detects bank format
3. System loads categories from nearby YAML or default
4. System parses transactions
5. System sends to LLM for categorization
6. System outputs categorized CSV

**Postcondition**: User has organized CSV with categories

### UC-02: Use Custom Categories

**Actor**: User
**Steps**:
1. User creates `categories.yaml` in project finance folder
2. User runs CLI pointing to statement in that folder
3. System auto-detects the YAML
4. Categories are applied

## 5. Success Criteria

- [ ] Can process the NomadFamily bank statement
- [ ] Correctly categorizes at least 80% of transactions
- [ ] Extracts meaningful beneficiary names
- [ ] Output CSV is usable in spreadsheet software

---
Last Updated: 2026-01-06
