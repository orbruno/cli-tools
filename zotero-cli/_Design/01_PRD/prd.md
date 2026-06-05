# Zotero CLI — Product Requirements Document

**Version**: 0.1
**Created**: 2026-05-11
**Author**: Orlando Bruno
**Status**: Draft
**Document Type**: PRD (precedes `/sdd:research`, `/sdd:adr`, `/sdd:spec`)

---

> **What this document is**: The product-level contract — *what* you are building, *for whom*, and *how you will know it worked*. It is the upstream artifact that downstream SDD documents (Research, ADR, Specs) consume.
>
> **What this document is NOT**: A technical spec. Do not specify architecture, libraries, or implementation here. That belongs in ADRs and Specs. The PRD says *"CLI must be agent-friendly"*; the spec says *how*.
>
> **How to fill this in**: Lead with evidence, not solutions. Quantify everything that can be quantified. State non-goals explicitly — especially for AI-assisted implementation, where omitted scope is not inferable.

---

## 1. Problem Statement

Literature research workflows involve repetitive, judgment-heavy metadata tasks: improving citation quality, renaming items, adding tags, enriching PDF metadata, and reading attached documents. These tasks are done today by hand inside the Zotero desktop GUI — one item at a time, with no scripting surface and no way for AI agents to participate.

The current workarounds are inadequate:
- The Zotero desktop GUI is click-driven and cannot be driven by agents or shell pipelines
- pyzotero is a Python library (not a CLI) requiring a Python environment; the recently-added `pyzotero-cli` wraps the web API only and is not optimised for agent use
- Community MCP servers exist (6 as of mid-2025) but all require a Python runtime, have limited CRUD coverage, and are not pipe-friendly

**Why now?** AI agents are becoming first-class research assistants. The "agent-first CLI" design pattern has crystallised in 2026 (JSON output, semantic exit codes, `--dry-run`, `--page-all`). Zotero has both a local REST API (no auth, GET-only) and a web API (full CRUD). A native Rust binary combining both — with zero runtime dependency — would give Claude Code and future agents a reliable, fast, composable interface to a researcher's entire library.

---

## 2. Goals & Success Metrics

### Goals

- G1: Enable AI agents (Claude Code) to read, search, and modify Zotero library items — papers, books, and references — without touching the Zotero GUI
- G2: Enable full metadata CRUD operations via shell pipeline: update titles, authors, tags, notes, and citation fields on any item
- G3: Provide access to attached PDFs — reading embedded text, extracting full-text content, adding annotations
- G4: Support text annotation/highlighting on items and attachments so agents can mark relevant passages during literature review

### Success Metrics

#### Impact Metrics

| Metric | Baseline | Target | Timeframe |
|--------|----------|--------|-----------|
| Literature review tasks completable without opening Zotero GUI | 0% | ~100% of metadata + annotation tasks | Within 1 research session using the CLI |
| Agent task completion rate (search → read → annotate → tag) | 0% (no agent surface exists) | ~100% with zero tool-use failures | Per research session |

#### Usage Metrics

| Metric | Target | Timeframe |
|--------|--------|-----------|
| CLI used in daily research sessions as primary Zotero interface | Daily use | From v1.0 |
| Agent (Claude Code) completes a 3-step task using only `--help` for discovery | Zero failures attributable to unclear output or missing flags | Per CLI release |

---

## 3. Non-Goals

*Critical for AI-assisted development: every boundary must be stated positively.*

- ❌ **MCP server mode** — following the CLI Creation Playbook decision (gws PR #275); at 100+ tool surfaces, MCP registration overhead is prohibitive. MCP server belongs in a separate project if ever needed.
- ❌ **Windows distribution** — macOS (ARM64 + x64) and Linux (x64 MUSL) only for v1; winget/Scoop are out of scope.
- ❌ **TUI / interactive terminal UI** — `htop`/`lazygit`-style interactive displays are out of scope; this is a one-shot, scriptable CLI only.
- ❌ **PDF OCR and text extraction from scanned PDFs** — reading text from PDFs with embedded text is in scope; OCR of image-only PDFs is not.
- ❌ **Zotero sync management** — the CLI accesses the library via API; it does not manage or trigger Zotero's own sync mechanism.
- ❌ **BetterBibTeX / zotfile plugin integration** — those are Zotero plugin concerns; the CLI operates on the standard Zotero API only.
- ❌ **Semantic / vector search** — full-text search via the Zotero API is in scope; embedding-based or AI-powered semantic search is not.

---

## 4. Target User / Personas

### Primary User

**Who**: Orlando Bruno — data scientist, AI engineer, and researcher managing a Zotero library of academic papers, books, and references across multiple active projects.

**Current behavior**: Opens the Zotero desktop GUI to manually update item metadata, add tags, and annotate PDFs — one item at a time, with no automation surface. Multi-item batch operations require writing custom pyzotero scripts, which is friction-heavy for one-off tasks during a research session.

**Goals**:
- Delegate metadata enrichment, tagging, and annotation tasks to AI agents (Claude Code) during literature research
- Query and pipe Zotero data into shell workflows (export citations, search by tag, list unread items)
- Annotate and read attached PDFs without switching to the GUI

**Context of use**: macOS, terminal-first workflow, using Claude Code as a primary AI interface. Research sessions are multi-step: searching → reading → annotating → tagging → exporting. Often done alongside code or writing work — needs to stay in the terminal.

**Technical proficiency**: Experienced — comfortable with Rust, Python, Go, shell pipelines; understands REST APIs and JSON; does not need basic scaffolding explained.

### Secondary Users

- AI agents (Claude Code, future agents) consuming the CLI as a first-class tool surface — their needs drive the agent-friendly design requirements (JSON stdout, `--dry-run`, semantic exit codes)

---

## 5. User Stories

### Story 1: Metadata Enrichment by Agent

> **As an** AI agent conducting literature research,
> **I want to** read and update item metadata (title, authors, abstract, publication date, DOI, journal),
> **so that** I can improve citation quality and fill in missing fields without Orlando opening the Zotero GUI.

**Acceptance criteria**:
- [ ] `zotero-cli items get --id <key>` returns full item metadata as JSON
- [ ] `zotero-cli items update --id <key> --json '{"title": "..."}' --dry-run` previews the change without executing
- [ ] `zotero-cli items update --id <key> --json '{"title": "..."}` applies the change; exits 0 on success
- [ ] Agent can drive the full get → update → verify cycle using only `--help` for discovery

### Story 2: Annotation and Highlighting on Attachments

> **As an** AI agent reading a paper,
> **I want to** add highlights, comments, and notes to specific passages in a PDF attachment,
> **so that** Orlando's Zotero library captures the agent's reading insights alongside the original document.

**Acceptance criteria**:
- [ ] `zotero-cli annotations create --parent <key> --text "..." --comment "..." --dry-run` previews the annotation
- [ ] Created annotations appear in Zotero desktop without requiring a manual sync
- [ ] `zotero-cli annotations list --parent <key>` returns all annotations for an attachment as JSON

### Story 3: Tagging and Insight Capture

> **As a** researcher (or agent acting on behalf of one),
> **I want to** add and remove tags, notes, and insight comments on any library item,
> **so that** items are organised and annotated for later retrieval without touching the GUI.

**Acceptance criteria**:
- [ ] `zotero-cli items tag --id <key> --add "machine-learning" --add "unread"` adds tags; exits 0
- [ ] `zotero-cli items tag --id <key> --remove "unread"` removes a tag; exits 0
- [ ] `zotero-cli notes create --parent <key> --content "..."` adds a child note to an item
- [ ] All mutations support `--dry-run` and return the planned operation as JSON

---

## 6. Functional Requirements

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-01 | The CLI shall support full CRUD on library items: `items list`, `items get`, `items update`, `items delete` | High |
| FR-02 | The CLI shall support annotation operations on attachments: `annotations list`, `annotations create`, `annotations delete` | High |
| FR-03 | The CLI shall support tag management on items: `items tag --add` and `items tag --remove` | High |
| FR-04 | The CLI shall support child note management: `notes create`, `notes list`, `notes update`, `notes delete` | High |
| FR-05 | The CLI shall support full-text extraction from PDF attachments with embedded text: `attachments read --id <key>` | High |
| FR-06 | The CLI shall operate in two API modes: local (localhost:23119, no auth, read-focused) and web (api.zotero.org, API key, full CRUD); mode selectable via flag or env var | High |
| FR-07 | The CLI shall support search and filtering: by title, tag, collection, item type, and full-text content | High |
| FR-08 | The CLI shall support export in at least BibTeX and RIS formats: `items export --format bibtex` | Medium |
| FR-09 | All list/search commands shall support `--page-all` flag that streams all pages as NDJSON | High |
| FR-10 | All stdout output shall be JSON or NDJSON; all diagnostics, errors, and warnings go to stderr as JSON | High |
| FR-11 | All mutation commands shall support `--dry-run` flag that previews the planned operation as JSON without executing | High |
| FR-12 | All irreversible operations (delete) shall require `--yes` flag; absent flag exits 2 with JSON explanation | High |
| FR-13 | The CLI shall use semantic exit codes: 0 = success, 1 = unexpected failure, 2 = argument misuse, 3 = validation error, 4+ = domain errors (not found, API error) | High |
| FR-14 | Every command's `--help` shall lead with a `Usage:` line and at least one `Example:` block | High |
| FR-15 | The CLI shall detect when Zotero is not running (local mode) and exit with an actionable JSON error on stderr | High |
| FR-16 | The CLI shall support `--library-id` and `--library-type` (user/group) flags for web API mode | Medium |

---

## 7. Non-Functional Requirements

| ID | Category | Requirement |
|----|----------|-------------|
| NFR-01 | Performance | Binary cold-start under 10ms (measured via `hyperfine`); important for tight agent loops |
| NFR-02 | Reliability | No crash on Zotero-not-running; emit actionable JSON error to stderr with suggestion to start Zotero |
| NFR-03 | Portability | Single static binary with zero runtime dependencies; targets: `aarch64-apple-darwin`, `x86_64-apple-darwin`, `x86_64-unknown-linux-gnu` |
| NFR-04 | Agent-safety | JSON output structure is stable across patch and minor versions; breaking output changes require a major version bump |
| NFR-05 | Security | API key never echoed to stdout; stored via env var (`ZOTERO_API_KEY`) or config file with 600 permissions |

---

## 8. Assumptions & Dependencies

### Assumptions

- Zotero desktop is installed and running for local API operations; CLI gracefully handles the not-running case
- Zotero API keys are valid indefinitely and do not require rotation
- Local API is GET-only (as of Zotero 8); all write operations must go through the web API
- Web API writes require `If-Unmodified-Since-Version` header; the CLI manages version tracking transparently
- The local API `users/0` shorthand resolves to the currently logged-in user's library
- Port 23119 is the default; overridable via `ZOTERO_PORT` env var

### Dependencies

- Zotero local REST API (localhost:23119) — `_Design/02_Research/R01_Zotero-Local-API.md`
- Zotero web API (api.zotero.org v3) — `_Design/02_Research/R02_Zotero-Web-API.md`
- CLI Creation Playbook: ADR-002 four-contract baseline, ADR-003 (Rust + Clap v4), ADR-004 (cargo-dist distribution)
- `orlandobruno/homebrew-tap` GitHub repository for Homebrew formula distribution

---

## 9. Open Questions

| Question | Owner | Resolution by | Status |
|----------|-------|---------------|--------|
| Default API mode: local-first with web fallback, explicit `--mode` flag, or auto-detect? | Orlando Bruno | ADR-001 | Open |
| Local API is GET-only — does this mean all writes must go through web API? If so, how does the CLI handle the case where web API credentials are not configured? | Orlando Bruno | ADR-001 | Open |
| PDF full-text reading: does the web API's full-text endpoint return extracted text, or do we need to download the PDF binary and extract locally? | Orlando Bruno | ADR research | Open |
| Auth storage: `ZOTERO_API_KEY` env var only, or also support a config file (`~/.config/zotero-cli/config.toml`)? | Orlando Bruno | ADR-002 | Open |
| Library ID: require explicit `ZOTERO_USER_ID` env var, or fetch it automatically from `/keys/<apiKey>` on first run and cache? | Orlando Bruno | ADR-002 | Open |
| Annotation write support: Zotero's annotation API (v3) — does it support creating highlights with position data (page number, rect) via the web API? | Orlando Bruno | R02 follow-up | Open |

---

## 10. Related Documents

### Upstream (informs this PRD)

- R01 — Zotero Local API: `../_Design/02_Research/R01_Zotero-Local-API.md`
- R02 — Zotero Web API: `../_Design/02_Research/R02_Zotero-Web-API.md`
- R03 — Existing Ecosystem: `../_Design/02_Research/R03_Existing-Ecosystem.md`

### Downstream (SDD pipeline — created from this PRD)

- ADR: `../03_ADR/` *(architectural decisions — API mode, auth, distribution)*
- Spec: `../04_Specs/active/` *(per-feature specs)*

---

## Status Log

| Date | Status | Note |
|------|--------|------|
| 2026-05-11 | Draft | Initial scaffold |
| 2026-05-11 | Draft | Initial fill-in — all 9 sections completed interactively |

---

**Last Updated**: 2026-05-11 by Orlando Bruno
**Next steps**: Fill in sections, then run `/sdd:adr` for API mode and auth decisions.
