# Bank Categorizer CLI — Product Requirements Document

**Version**: 0.3
**Created**: 2026-05-17
**Author**: Orlando Bruno
**Status**: Draft
**Document Type**: PRD (precedes `/sdd:research`, `/sdd:adr`, `/sdd:spec`)

---

> **What this document is**: The product-level contract — *what* you are building, *for whom*, and *how you will know it worked*. It is the upstream artifact that downstream SDD documents (Research, ADR, Specs) consume.
>
> **What this document is NOT**: A technical spec. Do not specify architecture, libraries, or implementation here. That belongs in `02_design.md` or an ADR. The PRD says *"sessions must survive browser refresh"*; the spec says *how*.
>
> **How to fill this in**: Lead with evidence, not solutions. Quantify everything that can be quantified. State non-goals explicitly — especially for AI-assisted implementation, where omitted scope is not inferable. Iterate; do not wait for completeness before sharing.

---

## 1. Problem Statement

Costa Rica bank statements (BCR) use terse, bank-internal transaction descriptions that are nearly unreadable for personal budgeting:

- `DTR:Pago_electronico_de_tarjet` — is this a credit card payment? Which card?
- `SINPE MOVIL Fabio_pintura_port` — a SINPE transfer, but who is Fabio and for what?
- `INS660270MARIROLGAR` — an insurance payment, but the full description is opaque.

Manually categorizing 60–120 transactions per monthly statement takes 30–45 minutes and is error-prone. Spreadsheet-formula approaches break with every new merchant or payee pattern. Existing budgeting apps (Fintoc, Wallet) do not support Costa Rican BCR accounts.

A second problem compounds this: the tool is currently tied to a single bank's CSV format (BCR). Every new bank — a German checking account, a US brokerage, a second Costa Rican bank — requires writing and shipping a new Python parser class. This prevents the tool from being useful across the user's full financial picture without code changes.

**Why now?** BAML has matured to provide type-safe, reliable structured output from LLMs — making it practical to build a single-purpose, low-maintenance local CLI that classifies transactions accurately with minimal prompt engineering. Decoupling the CSV parsing from code via a YAML adapter schema makes the same CLI usable for any institution whose export is a CSV.

---

## 2. Goals & Success Metrics

### Goals

- Goal 1: Eliminate manual categorization effort for monthly bank statements
- Goal 2: Produce a clean, enriched CSV usable directly in spreadsheet budget analysis
- Goal 3: Support per-project category customization without modifying the tool itself
- Goal 4: Make the CSV parser bank-agnostic — any institution's CSV export should be usable by defining a YAML adapter file, with no code changes

### Success Metrics

#### Impact Metrics (business outcomes)

| Metric | Baseline | Target | Timeframe |
|--------|----------|--------|-----------|
| Time to categorize a monthly statement | ~40 min manual | < 2 min end-to-end | At launch |
| Correct categorization rate | ~70% manual consistency | ≥ 80% LLM accuracy | At launch |
| Statements processable without code changes | 0 (manual) | Any BCR CSV | At launch |
| Banks supportable via YAML adapter only (no Python code) | 0 | ≥ 2 (BCR + one other) | v1.1 |

#### Usage Metrics (leading indicators — how the feature is actually used)

| Metric | Target | Timeframe |
|--------|--------|-----------|
| `bank-cat process` completes without error for a standard BCR CSV | 100% | At launch |
| Output CSV opens correctly in Numbers / Google Sheets | 100% | At launch |
| `--dry-run` previews correctly without LLM calls or file writes | 100% | At launch |

---

## 3. Non-Goals

**Critical for AI-assisted development**: An AI coding agent cannot infer scope from omission. Every boundary must be stated positively.

What this PRD does **not** cover (and why, and where it might go later):

- ❌ **Hardcoded parsers for additional banks** — new banks are supported by writing a YAML adapter file, not new Python classes. The existing `CostaRicaBCRParser` will be migrated to a YAML adapter as part of the bank-adapter feature; no new code-based parsers will be added.
- ❌ **Web UI or mobile interface** — `bank-cat` is a local CLI tool; no GUI, no web server, no hosted service.
- ❌ **Budget tracking or aggregation across statements** — the tool categorizes a single statement per invocation; time-series analytics and budget roll-ups are out of scope.
- ❌ **Real-time or scheduled processing** — no cron hooks, no bank API integration, no automatic statement fetching; the user provides the CSV manually.
- ❌ **Multi-currency consolidation** — BCR issues separate CSVs per currency (CRC vs USD); the tool processes one file at a time and does not cross-convert.
- ❌ **Team or multi-user mode** — this is a personal finance tool for a single user; no accounts, sharing, or permissions model.
- ❌ **LLM model selection as a CLI flag** — the model is configured via environment variable (`GOOGLE_API_KEY` + BAML client config); no `--model` flag in v1.

---

## 4. Target User / Personas

### Primary User

**Who**: Orlando Bruno — software engineer and freelancer based in Costa Rica, managing personal and household finances across BCR USD and CRC accounts.

**Current behavior**: Exports monthly statement CSV from BCR online banking, opens it in Numbers, manually adds a "Category" column, reads each description, and types a category. This takes ~40 minutes and produces inconsistent labels across months.

**Goals**: Have a categorized, analysis-ready CSV in under 2 minutes so monthly budget review is fast and consistent.

**Context of use**: macOS terminal (zsh), run once or twice per month per statement after downloading the CSV. No time pressure during execution; run locally, not in CI.

**Technical proficiency**: Full-stack developer comfortable with CLI tools, Python, environment variables, and YAML files. Does not need hand-holding for installation; does need clear error messages when something fails.

### Secondary Users (if any)

- None in v1. Tool is intentionally single-user, local-first.

---

## 5. User Stories

### Story 1: Process a Monthly Statement

> **As a** BCR account holder,
> **I want to** run `bank-cat process statement.csv -o categorized.csv`,
> **so that** I get a fully categorized CSV I can open in a spreadsheet for budget analysis.

**Acceptance criteria**:
- [ ] The command exits 0 and writes a CSV to the specified output path.
- [ ] Every row in the output has a non-empty `categoria`, `descripcion_limpia`, and `beneficiario`.
- [ ] The `monto` column is always positive; the `tipo` column is `debito` or `credito`.
- [ ] Rich progress feedback is shown in the terminal; plain JSON is printed when piped.
- [ ] At least 80% of transactions are assigned the correct category (verified against a reference set of 30 transactions).

### Story 2: Preview Without Side Effects

> **As a** user validating a new config file,
> **I want to** run `bank-cat process statement.csv --dry-run`,
> **so that** I can confirm the config loads and the batch plan is correct without making LLM calls or writing files.

**Acceptance criteria**:
- [ ] `--dry-run` exits 0 and prints a preview of the batch plan (transaction count, batch sizes, config path resolved).
- [ ] No LLM API call is made.
- [ ] No output file is written.
- [ ] The resolved config path is shown so the user can confirm which YAML was picked up.

### Story 3: Use Project-Specific Categories

> **As a** user tracking a specific property's finances,
> **I want to** place a `categories.yaml` in the same folder as my statement CSV,
> **so that** the tool automatically uses those categories without a `--config` flag.

**Acceptance criteria**:
- [ ] If `categories.yaml` is present alongside the input CSV, it is used without `--config`.
- [ ] `bank-cat config show <file>` prints the resolved config path and full category list.
- [ ] If no local YAML exists and no `--config` is given, the built-in default is used transparently.

### Story 5: Add Support for a New Bank via YAML

> **As a** user with a statement from a bank other than BCR,
> **I want to** create a YAML file that describes the CSV structure of that bank,
> **so that** I can process any bank's CSV export with the same `bank-cat process` command without writing Python code.

**Acceptance criteria**:
- [ ] A `bank-adapter.yaml` file placed next to the input CSV (or pointed to via `--adapter`) is loaded and used to parse the CSV.
- [ ] The adapter YAML defines: how to detect the bank format (content markers), which rows to skip, the delimiter, column name mappings to the standard schema (`fecha`, `descripcion`, `debito`, `credito`, `balance`), the amount/date formats, and the cell offset of the data table (row and column position within the file).
- [ ] A bank whose transaction table starts at row 6, column 3 (e.g. a metadata block occupies the top-left corner) is handled correctly by setting `header_row` and `skip_columns` in the adapter without any code changes.
- [ ] If no adapter is found and no built-in parser matches, exit code is 4 with an error that names the expected adapter file path.
- [ ] `bank-cat process statement.csv --dry-run` resolves and validates the adapter without calling the LLM, reporting which adapter was matched and how many rows were parsed.
- [ ] The BCR format is itself described by a built-in `bcr.yaml` adapter (migrated from the hardcoded parser) and ships with the tool as the reference implementation.

### Story 6: Handle Errors Gracefully  *(was Story 4)*

> **As a** user who gave a malformed CSV or wrong path,
> **I want to** receive a structured, actionable error message,
> **so that** I know exactly what went wrong and how to fix it.

**Acceptance criteria**:
- [ ] If the input file does not exist, exit code is 1 and stderr contains `{error, reason, suggestion, help}` JSON.
- [ ] If the CSV format is unrecognized, exit code is 4 and a domain-level error is returned.
- [ ] If `GOOGLE_API_KEY` is missing, the error message names the variable and links to setup docs.
- [ ] No Python stack traces are shown to the user in normal error paths.

---

## 6. Functional Requirements

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-01 | The system shall parse BCR CSV bank statements, skipping the 4-line header preamble and extracting all transaction rows. | High |
| FR-02 | The system shall resolve the category config from: (1) `--config` flag, (2) `categories.yaml` adjacent to input file, (3) built-in default. | High |
| FR-03 | The system shall send transactions to the LLM in batches of 25 (configurable in YAML) and collect structured output for all batches. | High |
| FR-04 | The system shall write a categorized CSV with columns: `fecha`, `descripcion_original`, `descripcion_limpia`, `beneficiario`, `categoria`, `monto`, `tipo`. | High |
| FR-05 | The system shall detect TTY vs pipe and route Rich output to TTY and JSON to stdout when piped. | High |
| FR-06 | The system shall write all errors to stderr as structured JSON: `{error, reason, suggestion, help}`. | High |
| FR-07 | The system shall support `--dry-run` to preview the operation (batch plan, config path) without LLM calls or file writes. | High |
| FR-08 | The system shall expose `bank-cat config show <file>` to display the resolved config and category list. | Medium |
| FR-09 | The system shall expose `bank-cat version` to return tool version as JSON. | Medium |
| FR-10 | The system shall use exit codes: 0=success, 1=failure, 2=argument misuse, 3=validation error, 4=domain/parse error. | High |
| FR-11 | The system shall auto-detect the bank format from CSV content by matching against loaded adapter definitions before falling back to an error. | Medium |
| FR-12 | The system shall default the output file path to `<input-stem>_categorized.csv` when `--output` is not specified. | Medium |
| FR-13 | The system shall load bank adapter YAML files that define CSV structure: detection markers, delimiter, skip/stop rules, column mappings, amount format, date format, and data table cell offset (`header_row`, `skip_columns`). | High |
| FR-14 | The adapter resolution order shall be: (1) `--adapter <path>` flag, (2) `bank-adapter.yaml` adjacent to the input CSV, (3) built-in adapters shipped with the tool (BCR is the reference). | High |
| FR-15 | The system shall ship a built-in `bcr.yaml` adapter that describes the BCR CSV format, replacing the hardcoded `CostaRicaBCRParser` as the canonical BCR implementation. | High |
| FR-16 | The system shall validate a loaded adapter against a JSON schema on startup and exit 3 (validation error) with an actionable message if the adapter is malformed. | Medium |
| FR-17 | `bank-cat process --dry-run` shall include the matched adapter name and row count in its JSON preview output. | Medium |
| FR-18 | The system shall expose `bank-cat adapter list` to print all available built-in and user-defined adapters as JSON. | Low |
| FR-19 | The adapter `csv` block shall support `header_row: int` (0-indexed row within the extracted section where the column header lives; default 0) and `skip_columns: int` (number of leading columns to discard before applying column mappings; default 0), enabling banks whose data table does not start at cell A1. | High |

---

## 7. Non-Functional Requirements

| ID | Category | Requirement |
|----|----------|-------------|
| NFR-01 | Performance | The tool shall process a 100-transaction statement end-to-end in under 60 seconds on a standard broadband connection (4 batches of 25 at ~10s/batch). |
| NFR-02 | Reliability | Batch failures shall be retried once before surfacing an error; partial results shall not be written to the output file. |
| NFR-03 | Portability | The tool shall run on macOS (Apple Silicon) and Linux without modification; Windows is not supported. |
| NFR-04 | Privacy | No transaction data shall be logged to disk; LLM calls go directly to the provider API; no telemetry. |
| NFR-05 | Maintainability | Python 3.11+, `uv` for dependency management, BAML for LLM orchestration; no vendored LLM SDK calls. |
| NFR-06 | Observability | `--dry-run` shall produce enough output to diagnose config resolution and batch planning without running the LLM. |
| NFR-07 | Test coverage | ≥ 80% line coverage across parser, categorizer, config, output, and error modules. |

---

## 8. Assumptions & Dependencies

### Assumptions

- BCR continues to export statements in the current 7-column CSV format with a 4-line header preamble.
- A valid `GOOGLE_API_KEY` is available in the environment for Gemini API access.
- The user runs the tool locally (not in a containerized or headless CI environment) for the primary use case.
- Transaction descriptions in BCR CSVs contain enough signal (merchant name, transfer type, code) for an LLM to categorize with ≥ 80% accuracy given the provided category list.
- The BAML-generated Python client is checked in (`app/models/baml_client/`) and does not require a separate build step at runtime.

### Dependencies

- **BAML** (`baml-py`) — LLM orchestration, type-safe structured output, retry policy.
- **Google Gemini API** (via BAML `CustomHaiku` client) — primary LLM provider; requires `GOOGLE_API_KEY`.
- **Typer** — CLI framework; `bank-cat` binary via `pyproject.toml` entry point.
- **Rich** — terminal output; TTY detection gates its use.
- **pandas** — CSV parsing and output serialization.
- **pydantic-settings** — environment variable loading for API keys and optional overrides.
- **uv** — package manager; `uv run` is the canonical execution path.

---

## 9. Open Questions

| Question | Owner | Resolution by | Status |
|----------|-------|---------------|--------|
| Should batch failures surface partial results (rows from successful batches) or always fail completely? | Orlando Bruno | 2026-06-01 | Open |
| Is a `--categories` flag (pass category list inline) worth adding alongside `--config`? | Orlando Bruno | 2026-06-01 | Open |
| Should `--dry-run` output include a sample of parsed raw transactions so the user can verify the parser? | Orlando Bruno | 2026-06-01 | Open |
| When BCR changes their CSV format, how does the tool detect and fail gracefully vs. silently misparse? | Orlando Bruno | 2026-06-15 | Open |
| Is 80% categorization accuracy a sufficient threshold, or should uncategorized transactions be flagged for manual review in the output? | Orlando Bruno | 2026-06-01 | Open |
| What is the minimum adapter YAML schema that covers BCR (multi-line header, stop marker) and a simple flat CSV (e.g. N26 Germany)? | Orlando Bruno | 2026-06-15 | Open |
| Should adapters support column name patterns (regex) in addition to exact strings, to handle localized column headers? | Orlando Bruno | 2026-06-15 | Open |
| When an adapter is ambiguous (two adapters match the same CSV), should the tool fail loudly or apply precedence silently? | Orlando Bruno | 2026-06-15 | Open |

---

## 10. Related Documents

### Upstream (informs this PRD)

- Requirements spec: `../../specs/01-requirements.md`
- Architecture spec: `../../specs/02-architecture.md`
- Data models spec: `../../specs/03-data-models.md`

### Downstream (SDD pipeline — created from this PRD)

- Research: `../02_Research/` *(exploration of options before committing)*
- ADR: `../03_ADR/` *(architectural decisions made for this product)*
- Spec: `../04_Specs/active/` *(feature-level requirements derived from this PRD)*

---

## Status Log

| Date | Status | Note |
|------|--------|------|
| 2026-05-17 | Draft | Initial scaffold — filled from existing specs and project context |
| 2026-05-18 | Draft | v0.2 — added bank-adapter YAML feature: Goal 4, Story 5, FR-13–FR-18, 3 open questions; revised Non-Goals |
| 2026-05-18 | Draft | v0.3 — added cell offset support: FR-19 (`header_row`, `skip_columns`); updated FR-13 and Story 5 acceptance criteria |

---

**Last Updated**: 2026-05-18 by Orlando Bruno (v0.3)
**Next steps**: Once this PRD is stable, run `/sdd:research <topic>` to explore implementation options, or `/sdd:spec <feature-name>` for specific features.
