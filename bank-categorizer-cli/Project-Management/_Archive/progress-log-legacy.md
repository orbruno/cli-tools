# Legacy Progress Log

> Archived from `PROGRESS.md` on 2026-05-18. Superseded by `Project-Management/`.

## 2026-01-06 — Full Implementation

- Created project folder structure
- Created specs/ with requirements, architecture, data models
- Created pyproject.toml, .python-version, .gitignore, .env.example
- Created BAML files (generators, clients, categorizer)
- Generated BAML client
- Created BCR parser, categorizer, Typer CLI
- Installed dependencies, CLI working

## 2026-05-17 — Shirlando Use Case + Migration

- Moved from Finance/Financiero__Dev/ to Software-Dev/CLI-Tools/ (permanent home)
- Design decisions for Shirlando use case captured (DKB + BAC San José, rules-first, PDF report)

## 2026-05-18 — Parallel Session Refactor

- _Dev/ and _Design/ folder structure created
- PRD v0.2 written (bank-adapter YAML feature, Goals 1-4, Stories 1-6)
- errors.py, output.py extracted
- Test suite expanded (test_cli.py, test_errors.py, test_output.py, test_parser.py)
