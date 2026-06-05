# E3 — Shirlando Finance Report

**Status**: Planned
**Use case**: Monthly shared finance overview for Orlando + Shirin (Köln)

## Goal

A single `bank-cat report` command that takes DKB (EUR) and BAC San José (USD) CSV exports and generates a shareable PDF with four sections.

## Report Sections

1. **Cash Level** — current balance per account
2. **Monthly Summary by Category** — table: category, DKB, BAC, total
3. **Balance Tracker** — running totals across both accounts
4. **Shared Expense Report** — who paid what, net balance

## Target Command

```bash
bank-cat report \
  --dkb ~/path/to/dkb.csv \
  --bac ~/path/to/bac.csv \
  --config _Dev/config/shirlando.yaml \
  -o ~/Desktop/shirlando-2026-05.pdf
```

## Config Layers

| File | Purpose |
|------|---------|
| `config/banks/dkb.yaml` | DKB CSV structure |
| `config/banks/bac_san_jose.yaml` | BAC CSV structure |
| `config/shirlando.yaml` | Categories, keywords, ownership metadata |

## Stories

| ID | Story | Priority | Status |
|----|-------|----------|--------|
| E3-S1 | DKB bank adapter YAML | High | To Do |
| E3-S2 | BAC San José bank adapter YAML | High | To Do |
| E3-S3 | Rule-based categorization (keywords/regex, LLM fallback) | High | To Do |
| E3-S4 | `shirlando.yaml` categories config | High | To Do |
| E3-S5 | `report` command — Markdown report builder | High | To Do |
| E3-S6 | PDF generation via `md2pdf` | High | To Do |

## Notes

- PDF via `~/.local/bin/md2pdf input.md output.pdf`
- Rule-based first: keyword/regex from `shirlando.yaml` → LLM only for unmatched
- BAML/Gemini client already wired in `_Dev/` — just needs conditional invocation

## ⚠️ Review Before Implementing

A separate, more mature DKB project already exists at:
`~/Documents/Areas/Software-Dev/Dev--Shirlando/DKB script/`

It has its own BAML setup, parsers, notebooks, and tests. **Do not duplicate this work.**
Decide first: merge it into bank-categorizer-cli, or treat them as separate tools.

Also: a real DKB CSV is already available at:
`~/Documents/Areas/Personal/Shirlando/20-Finances/25-01-2026_Umsatzliste_Girokonto_DE84120300001204110934.csv`

## DKB CSV Format (verified from real statement)

- Delimiter: `;`
- Encoding: UTF-8 (BOM)
- Skip rows: 4 (account info, period, balance, blank — row 5 is headers)
- Key columns: `Buchungsdatum`, `Zahlungsempfänger*in`, `Verwendungszweck`, `Betrag (€)`, `Umsatztyp`
- Amount format: German decimal (`-9,29`, `163,34 €`)
- Transaction type: `Eingang` (credit) / `Ausgang` (debit)
