# E2 — Bank Adapter Framework

**Status**: In Progress
**Started**: 2026-05-18

## Goal

Replace all hardcoded bank parsers with a generic CSV parser driven by YAML adapter files. Adding a new bank requires only a YAML file — no Python code.

## Adapter YAML Schema

```yaml
bank: dkb
encoding: utf-8
delimiter: ";"
skip_rows: 4
currency: EUR
detection:
  content_markers:
    - "Buchungsdatum"
columns:
  date: "Buchungsdatum"
  description: "Verwendungszweck"
  amount: "Betrag (EUR)"
  balance: "Gläubiger-ID"
```

## Stories

| ID | Story | Priority | Status |
|----|-------|----------|--------|
| E2-S1 | Migrate BCR hardcoded parser to `bcr.yaml` adapter | High | To Do |
| E2-S2 | Generic CSV parser driven by bank YAML adapter | High | To Do |
| E2-S3 | Adapter auto-detection from CSV content markers | Medium | To Do |
| E2-S4 | `bank-cat adapter list` command | Low | To Do |

## Notes

- BCR format: Latin-1 encoding, 4-line header preamble, stop marker row
- Built-in adapters ship in `_Dev/config/banks/`
- User adapters: place `bank-adapter.yaml` alongside input CSV or pass `--adapter`
