# Bank Categorizer CLI

CLI tool to categorize bank statements using LLM (Gemini) via BAML.

## Features

- **Multi-bank support**: Extensible parsers (currently Costa Rica BCR)
- **LLM-powered categorization**: Uses Gemini to intelligently categorize transactions
- **Project-specific config**: YAML categories file per project
- **Rich output**: Extracts category, clean description, and beneficiary

## Installation

```bash
# Navigate to the dev folder
cd ~/Documents/Areas/Software-Dev/CLI-Tools/bank-categorizer-cli/_Dev

# Install dependencies
uv sync

# Generate BAML client
uv run baml-cli generate --from app/models/baml_src

# Copy and configure environment
cp .env.example .env
# Edit .env with your GOOGLE_API_KEY
```

## Usage

### Basic Usage

```bash
# Dry-run first (no LLM call, no file written)
bank-cat process statement.csv --dry-run

# Process a bank statement
bank-cat process statement.csv -o output.csv
```

### With Project-Specific Categories

Place a `categories.yaml` file next to your bank statement — it's auto-detected:

```
my-project/
├── Finance/
│   ├── statement.csv
│   └── categories.yaml    # Auto-detected!
```

```bash
bank-cat process my-project/Finance/statement.csv
```

### Explicit Config

```bash
bank-cat process statement.csv --config /path/to/categories.yaml
```

### Show Config

```bash
bank-cat config show path/to/statement.csv
```

## Configuration

### categories.yaml

```yaml
version: 1

categories:
  - name: "Hipoteca"
    description: "Pagos de hipoteca"
    keywords:
      - fideicomiso
      - hipoteca

  - name: "Seguros"
    keywords:
      - INS
      - seguro

settings:
  default_category: "Otros"
  batch_size: 25
```

## Output

The tool generates a CSV with:

| Column | Description |
|--------|-------------|
| fecha | Transaction date |
| descripcion_original | Original bank description |
| descripcion_limpia | Human-readable description |
| beneficiario | Extracted person/company name |
| categoria | Assigned category |
| monto | Transaction amount |
| tipo | debito or credito |

## Project Structure

See `specs/` folder for detailed specifications.

## Development

All dev commands run from `_Dev/`:

```bash
cd _Dev

# Run tests
uv run pytest tests/

# Run with coverage
uv run pytest tests/ --cov=app --cov-report=term-missing

# CLI help
uv run bank-cat --help
```

## Project layout

```
bank-categorizer-cli/
├── _Design/          # SDD design docs (PRD, ADRs, specs)
├── _Dev/             # Source code
│   ├── app/          # Python package
│   ├── config/       # Default categories YAML
│   ├── specs/        # Implementation specs
│   ├── tests/        # Test suite
│   └── pyproject.toml
├── README.md
└── SKILL.md          # Agent onboarding
```

## License

MIT
