# Zotero CLI — Design

**Created**: 2026-05-11
**Author**: Orlando Bruno
**Scope**: Full setup (Research + ADR + Specs)

Agent-friendly Rust CLI for Zotero — wrapping the Zotero local API (localhost:23119) and/or web API (api.zotero.org).

## Structure

```
_Design/
├── README.md          ← You are here
├── 01_PRD/            ← Product intent (run /sdd:prd to populate)
├── 02_Research/       ← Exploration and context-gathering
├── 03_ADR/            ← Architecture Decision Records
│   └── ADR-NNN__[area]__topic.md
└── 04_Specs/          ← Feature specifications (requirements → design → tasks)
    ├── active/        ← In-progress specs
    └── archive/       ← Completed specs
```

## Layering Convention

| Level | Contains | Purpose |
|-------|----------|---------|
| `01_PRD/` | Product Requirements Document | What we're building and why |
| `02_Research/` | Exploration docs | Context-gathering, option comparison |
| `03_ADR/` | Architecture Decision Records | Decisions with full rationale |
| `04_Specs/` | Feature specifications | Requirements → Design → Tasks |

## Workflow

1. **Research** — Explore Zotero APIs, existing tools, ecosystem (`/sdd:research`)
2. **PRD** — Define the product intent (`/sdd:prd`)
3. **ADR** — Record architectural decisions with rationale (`/sdd:adr`)
4. **Spec** — Define requirements → design → tasks (`/sdd:spec`)
5. **Scaffold** — `/cli-rust-scaffold`
6. **Implement** — Fill command stubs
7. **Archive** — Move completed specs to `04_Specs/archive/`

## Conventions

- **Diagrams**: Always use Mermaid (never ASCII art)
- **Cross-references**: Use relative paths between documents
- **Status values**: Draft | In Review | Approved | Implemented | Deprecated
- **ADR naming**: `ADR-NNN__[area]__topic.md`

## CLI Creation Playbook Reference

All design decisions follow the CLI Creation Playbook:
- ADR-002 four-contract baseline (Output / Control / Discoverability / Safety)
- Rust + Clap v4 (ADR-003)
- cargo-dist for macOS + Linux distribution (ADR-004)

Playbook location: `~/Documents/Areas/Playbook/Code/CLI-Creation/`

---

Last Updated: 2026-05-11
