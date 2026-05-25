# Architecture Decision Records

ADRs for bank-categorizer-cli. Each record captures a significant architectural or technology decision with full rationale.

## Records

| # | Area | Title | Date | Status |
|---|------|-------|------|--------|
| — | — | No ADRs yet | — | — |

## When to Create an ADR

- Making an architectural or technology choice
- Choosing between approaches with trade-offs
- A decision that affects multiple components
- Something future-you will wonder "why did we do it this way?"

## Naming Convention

`ADR-NNN__[area]__slug.md` — Three-digit number, area code, kebab-case slug. Double underscores separate each segment.

### Area Codes

| Code | Area |
|------|------|
| `sys` | System / cross-cutting |
| `cli` | CLI interface / UX |
| `llm` | LLM / BAML integration |
| `data` | Data parsing / CSV processing |
| `cfg` | Configuration |

Custom area codes are allowed (lowercase, 2-4 chars).

### Examples

- `ADR-001__llm__baml-gemini-selection.md`
- `ADR-002__data__csv-parsing-strategy.md`
- `ADR-003__sys__output-format-tty-detection.md`

## ADR Lifecycle

```
Draft → In Review → Approved → Implemented
                              → Deprecated (if superseded)
```

---

Last Updated: 2026-05-17
