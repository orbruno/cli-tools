# SKILL: bank-cat

## What this CLI does

`bank-cat` categorizes bank statement CSV exports using an LLM (Gemini via BAML).
It parses Costa Rica BCR statements, classifies each transaction into user-defined
categories, optionally assigns it to a project, and writes a categorized CSV.

## Installation

```bash
cd ~/Documents/Areas/Software-Dev/CLI-Tools/bank-categorizer-cli
uv sync
uv run baml-cli generate --from app/models/baml_src  # generate BAML client
cp .env.example .env && vi .env                       # set GOOGLE_API_KEY
```

## Authentication

Set `GOOGLE_API_KEY` in `.env` (or export it):

```bash
export GOOGLE_API_KEY=your-key-here
```

## Common operations

```bash
# Dry-run: preview what would happen (no LLM, no file written)
bank-cat process statement.csv --dry-run

# Process (writes statement_categorized.csv)
bank-cat process statement.csv

# Process with explicit output path and custom config
bank-cat process statement.csv -o out.csv -c ~/Finance/categories.yaml

# Show resolved config for an input file
bank-cat config show statement.csv

# Version
bank-cat version
```

## Output (non-TTY / piped)

`stdout` is always JSON when not a terminal:

```bash
bank-cat process statement.csv | jq '.data[0]'
# {
#   "fecha": "02/01/2025",
#   "descripcion_original": "TEF A : 908787542",
#   "descripcion_limpia": "Transferencia banco",
#   "beneficiario": "Persona X",
#   "categoria": "Transferencias",
#   "proyecto": "",
#   "monto": 250.0,
#   "tipo": "debito"
# }
```

Dry-run JSON:

```bash
bank-cat process statement.csv --dry-run | jq .
# {
#   "dry_run": true,
#   "operation": "process",
#   "input_file": "/abs/path/statement.csv",
#   "output_file": "/abs/path/statement_categorized.csv",
#   "config_file": "/abs/path/categories.default.yaml",
#   "transactions_found": 42
# }
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Unexpected failure |
| 2 | Argument misuse (missing required flag) |
| 3 | Validation error |
| 4 | Domain error (file not found, parse error, API error) |

## Error format (stderr)

All errors are JSON on stderr:

```json
{
  "error": "config file not found",
  "reason": "No category config found. Searched: ...",
  "suggestion": "Place a categories.yaml next to your input file or pass --config",
  "help": "bank-cat process --help"
}
```

## Configuration (categories.yaml)

```yaml
version: 1

categories:
  - name: "Hipoteca"
    keywords: [fideicomiso, hipoteca]
  - name: "Seguros"
    keywords: [INS, seguro]

projects:
  - nombre: "Casa"
    descripcion: "Gastos relacionados con la casa"
    keywords: [hipoteca, reparacion]
    fecha_inicio: "2024-01-01"
    fecha_fin: "2024-12-31"

settings:
  default_category: "Otros"
  batch_size: 25
```

Config resolution order (first match wins):
1. `--config <path>` flag
2. `categories.yaml` next to the input file
3. Built-in default (`config/categories.default.yaml`)
