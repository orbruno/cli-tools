# Product Backlog — bank-categorizer-cli

**Last Updated**: 2026-05-18

---

## Epics Roadmap

| Epic | Name | Status |
|------|------|--------|
| E1 | Foundation — BCR Categorizer | Done |
| E2 | Bank Adapter Framework | In Progress |
| E3 | Shirlando Finance Report | Planned |

---

## Backlog

### E2 — Bank Adapter Framework

| ID | Story | Priority | Points | Status |
|----|-------|----------|--------|--------|
| E2-S1 | Migrate BCR hardcoded parser to `bcr.yaml` adapter | High | 3 | To Do |
| E2-S2 | Generic CSV parser driven by bank YAML adapter | High | 5 | To Do |
| E2-S3 | Adapter auto-detection from CSV content markers | Medium | 3 | To Do |
| E2-S4 | `bank-cat adapter list` command | Low | 1 | To Do |

### E3 — Shirlando Finance Report

| ID | Story | Priority | Points | Status |
|----|-------|----------|--------|--------|
| E3-S1 | DKB bank adapter YAML | High | 2 | To Do |
| E3-S2 | BAC San José bank adapter YAML | High | 2 | To Do |
| E3-S3 | Rule-based categorization (keywords/regex, LLM fallback) | High | 5 | To Do |
| E3-S4 | `shirlando.yaml` categories config | High | 2 | To Do |
| E3-S5 | `report` command — Markdown report builder | High | 5 | To Do |
| E3-S6 | PDF generation via `md2pdf` | High | 2 | To Do |

---

## Completed

| ID | Story | Completed |
|----|-------|-----------|
| E1-S1 | Project scaffold (uv, pyproject, BAML) | 2026-01-06 |
| E1-S2 | BCR CSV parser (hardcoded) | 2026-01-06 |
| E1-S3 | LLM categorization via BAML/Gemini | 2026-01-06 |
| E1-S4 | CLI entry point (Typer + Rich) | 2026-01-06 |
| E1-S5 | Structured error handling + exit codes | 2026-05-18 |
| E1-S6 | `--dry-run` flag | 2026-05-18 |
| E1-S7 | TTY/pipe output routing | 2026-05-18 |
| E1-S8 | PRD v0.2 + _Design/ SDD structure | 2026-05-18 |
| E1-S9 | Project moved to CLI-Tools, _Dev/ refactor | 2026-05-18 |
