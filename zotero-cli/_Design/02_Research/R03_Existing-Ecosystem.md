# R03 — Existing Zotero Tooling Ecosystem

**Date**: 2026-05-11
**Status**: Complete
**Feeds into**: ADR-001 (API mode selection), PRD (differentiation)

---

## Summary

A meaningful ecosystem already exists around the Zotero API: one mature Python library (pyzotero), two Python CLI wrappers of varying quality, at least five active MCP server implementations, and rudimentary Rust/Go/Node clients. The key gap is a single, native-binary, Rust CLI purpose-built for agent-driven use in shell pipelines — fast startup, no runtime dependency, machine-readable output, and full read/write over both local and web APIs.

---

## pyzotero

**GitHub**: https://github.com/urschrei/pyzotero
**PyPI**: `pyzotero`
**Docs**: https://pyzotero.readthedocs.io/en/latest/
**Current version**: 1.11.1 (docs) / 1.6.11 (PyPI, as of March 2025 release train)
**Python minimum**: 3.7+; the companion CLI wrapper requires 3.10+
**Maintenance**: Actively maintained. Multiple releases in late 2024 and early 2025; new features are rare but bug fixes are regular.

### What it is

pyzotero is the canonical Python client for the Zotero Web API v3. It is a **library**, not a CLI. It wraps the full REST surface and is the foundation that most other Python Zotero tooling is built on.

### Operations supported

Full Zotero API v3 coverage:
- Items: list, get, create, update, delete, count, versions
- Items: children, attachments, full-text content
- Items: bibliography (`bib`), citation formatting, export formats (bibtex, atom, json, keys, versions)
- Collections: list, get, create, update, delete, items within collections
- Tags: list, search, delete, add to items
- Saved searches: get, delete (cannot be run via API — Zotero limitation)
- Groups: list, membership
- Full-text: get and set indexed full-text content for items
- Pagination, sorting, filtering by item type, date, tag, query string

### CLI entrypoint

pyzotero itself has an **optional CLI** added recently, scoped to the local Zotero API (Zotero 7 desktop app, local API must be enabled). This CLI is read-only as of late 2024 — the local API itself only allows read requests at that point.

---

## Other Python Tools

### 1. pyzotero-cli (chriscarrollsmith)

**GitHub**: https://github.com/chriscarrollsmith/pyzotero-cli
**PyPI**: `pyzotero-cli`
**Python minimum**: 3.10+
**Purpose**: AI-agent-friendly CLI wrapper over pyzotero. Explicitly designed for use by Cline, Cursor, and similar coding agents.

**Command groups and operations:**
- `items`: list, get, create, update, delete, add-tags, children, count, versions, bib, citation
- Collections, tags, attachments, saved searches, full-text, groups
- Supports multiple profiles, env-var config, local Zotero instance (read-only), interactive setup
- Ships example "Rules for AI" markdown in the repo for agent prompt injection

**Status**: Recently published (2024–2025), appears active. Most complete Python CLI found.

### 2. jbaiter/zotero-cli

**GitHub**: https://github.com/jbaiter/zotero-cli
**Status**: Effectively abandoned. Originally written for Python 2.7. Python 3 compatibility issues reported as early as 2016 (issue #5: `add-note` fails on Python 3). Open issues span 2017–2025 with no resolution. Multiple users have asked whether the project is still maintained.

**Features when it worked**: search, list items, edit notes, open attachments. Basic CRUD.

### 3. zotero-cli-tool (dhondta / Tinyscript)

**GitHub**: https://github.com/dhondta/zotero-cli
**PyPI**: `zotero-cli-tool`
**Purpose**: Sorting, filtering, and exporting Zotero references. Not a general-purpose CRUD tool.

**Features:**
- List/filter references in terminal tables
- Export to CSV, HTML, JSON, Markdown, RST, XML, XLSX, YAML
- PageRank-style relevance ranking weighted by publication year
- Mark items as read/unread, relevant/irrelevant, ignored
- PrivateGPT integration for asking questions over local Zotero documents

**Status**: Has PyPI releases and Read the Docs; niche focus on analytics/export rather than library management.

### 4. zot (DrAnomalocaris)

**GitHub**: https://github.com/DrAnomalocaris/zot
**Status**: Minimal/experimental. Described simply as a "cli zotero interface." Limited information available; not widely adopted.

---

## Rust / Go / Node Clients

### Rust

**Eonm/zotero** (primary crate)
- GitHub: https://github.com/Eonm/zotero
- crates.io: `zotero`
- Provides basic get/delete operations on items and collections. Last meaningful activity appears to be 2020–2021 (confirmed stale from lib.rs listing). Alpha-quality; version 0.0.1-alpha published.
- **Not production-ready. Effectively unmaintained.**

**chriskrycho/zotero-api-rs**
- GitHub: https://github.com/chriskrycho/zotero-api-rs
- Focuses on type definitions (serde serialization/deserialization) for Zotero API responses, not a full HTTP client.
- Personal/experimental project; uncertain maintenance status.

**Summary**: No production-quality Rust Zotero client exists. The `zotero` crate is alpha/stale; `zotero-api-rs` provides types only.

### Go

**je4/zsync**
- pkg.go.dev: `github.com/je4/zsync/v2/pkg/zotero`
- A Go package for Zotero API access embedded in a larger sync tool (zsync, which syncs Zotero with reMarkable).
- Not a standalone Zotero API library. Rate-limit/backoff handling included. Scope is narrow.

**Summary**: No standalone Go Zotero API client library exists.

### Node.js / TypeScript

**tnajdek/zotero-api-client**
- GitHub: https://github.com/tnajdek/zotero-api-client
- npm: `zotero-api-client`
- Lightweight, minimalistic; works in both Node and browser. No abstraction over Zotero data model. Full test coverage. Actively used by zotero.org web client.

**zotero/zotero-api-node** (official but old)
- GitHub: https://github.com/zotero/zotero-api-node
- Last published ~10 years ago (v0.4.1). Provides Client/Library/Message/Stream abstractions. Considered legacy.

**OpenDevEd/zotero-lib**
- GitHub: https://github.com/OpenDevEd/zotero-lib
- npm: `zotero-lib`
- TypeScript library **and** CLI tool. Part of the OpenDevEd zotzen academic library management ecosystem. Version 1.1.0 published ~2 months ago (confirmed active as of early 2026).

**Summary**: Node/TS has better coverage than Rust/Go. `zotero-api-client` is the lightest and most reliable library; `zotero-lib` is the most featureful TypeScript CLI alternative.

---

## MCP Servers

The MCP ecosystem for Zotero exploded in 2024–2025. At least six distinct implementations exist.

### 54yyyu/zotero-mcp

**GitHub**: https://github.com/54yyyu/zotero-mcp
**Status**: Most prominent; actively maintained. Last update confirmed March 2026.
**Language**: Python
**Installation**: macOS GUI installer (DMG), one-click scripts for Mac/Windows, pypi

**Tools exposed:**
- Search items (keyword + semantic/vector-based similarity)
- Get item metadata
- Get item full text (PDFs, attachments)
- Extract PDF annotations (including images)
- Access notes
- Write support (uncertain scope — default install is read+write)

**Notable**: Includes AI-powered semantic search with multiple embedding backends (default free, OpenAI, Gemini). Listed on MCP registries (Glama, PulseMCP, mcpservers.org).

### kujenga/zotero-mcp

**GitHub**: https://github.com/kujenga/zotero-mcp
**PyPI**: `zotero-mcp`
**Python minimum**: 3.11+
**Status**: Actively maintained; CI workflows present; used as reference implementation in community forums.

**Tools exposed:**
- `zotero_search_items` — keyword text search
- `zotero_item_metadata` — full metadata for a specific item
- `zotero_item_fulltext` — full text of item (PDF content)

**API support**: Both local Zotero desktop API (`localhost:23119`) and Zotero Web API. Falls back to Web API if local unavailable. Full-text via local API required Zotero Beta Build as of March 2025; will be standard in Zotero 7.1+.

**Notes**: Intentionally minimal tool surface ("small but maximally useful"). Docker deployment option available.

### BirdInTheTree/zotero-mcp

**GitHub**: https://github.com/BirdInTheTree/zotero-mcp
**Status**: Active. Distinguishes itself as one of the first with **full write support**.
**Language**: Python 3.11+; requires `uv`

**Tools exposed (read + write):**
- Search items
- Manage collections
- Create new items
- Find and merge duplicates
- Import BibTeX
- Tag management

**API support**: Local mode (`localhost:23119`) with automatic fallback to Web API if local unavailable.

### cookjohn/zotero-mcp

**GitHub**: https://github.com/cookjohn/zotero-mcp
**Status**: Active as of March 2026.
**Type**: Zotero **plugin** (not a standalone server) — runs an integrated MCP server inside Zotero using Streamable HTTP protocol. No separate server installation required.

**Features**: Full-text analysis, metadata management, semantic search, Q&A over library. Targets Claude, ChatGPT integration.

### swairshah/zotero-mcp-server

**GitHub**: https://github.com/swairshah/zotero-mcp-server
**Status**: Exposes local Zotero repository to MCP clients. Appears earlier/simpler than the above. Maintenance status uncertain.

### introfini/mcp-server-zotero-dev

**GitHub**: https://github.com/introfini/mcp-server-zotero-dev
**Purpose**: Niche — developer tooling for **building Zotero plugins**, not for library management. 26 tools for screenshots, DOM inspection, JS execution, build integration, and debugging.

### kaliaboi/mcp-zotero

**Listed on**: mcpservers.org
**Tools**: `get_collections`, `get_collection_items`, `get_item_details`
**Status**: Read-only, minimal surface. Less prominent than kujenga or 54yyyu.

---

## Shell-Based Integrations

### BetterBibTeX for Zotero

**Site**: https://retorque.re/zotero-better-bibtex/
**Type**: Zotero plugin (not CLI)
**Role**: Manages cite keys, auto-exports `.bib` files to disk on change. Exposes a JSON-RPC API at `localhost:23119/better-bibtex/json-rpc` for programmatic access.

**CLI relevance**: Its auto-export means a `zotero-cli` can read/watch exported `.bib` files. Its JSON-RPC endpoint is used by editors (Emacs/Vim/VS Code plugins) for cite-key insertion. `zotero-cli` could wrap this endpoint.

### ZotFile

**Status**: Largely superseded by Zotero 7's built-in file management (Zotero 7 natively handles PDF renaming/moving). ZotFile still works with Zotero 6 but is not being updated for Zotero 7.

### Alfred — ZotHero

**GitHub**: https://github.com/deanishe/zothero
**Alfred Gallery**: https://alfred.app/workflows/giovanni/zothero/
**Type**: Alfred workflow
**Features**: Searches Zotero SQLite database directly. Copies citations to clipboard. Requires BetterBibTeX. Default keyword: `zot <query>`.

### Alfred — BetterBibTeX workflow

**GitHub**: https://github.com/alanzchen/zotero-better-bibtex-alfred
**Type**: Alfred workflow for cite-key insertion via BetterBibTeX JSON-RPC.

### Raycast — Search Zotero

**URL**: https://www.raycast.com/reckoning-dev/zotero
**Type**: Raycast extension
**Features**: Reads local Zotero SQLite database. Integrates with BetterBibTeX for CSL-style and BibTeX export. Issues reported with Zotero 7 beta + BBT compatibility (2024).

### Pandoc / Academic Writing Workflows

Popular shell workflow pattern: Zotero → BetterBibTeX auto-export `.bib` → Pandoc cite-key resolution → LaTeX/DOCX output. No single CLI tool encapsulates this; it is a manual pipeline. Alfred/Keyboard Maestro macros are commonly used to stitch steps together.

---

## Gap Analysis

**What does NOT exist:**

1. **A native binary CLI with zero runtime dependency.** Every existing tool requires Python 3.10–3.11+, uv, or a Node.js runtime. A compiled Rust binary runs anywhere with no setup.

2. **Fast startup for agent use in tight loops.** Python CLI tools have 200–500ms cold-start overhead. A Rust binary starts in milliseconds — critical when an LLM agent calls the tool dozens of times per session.

3. **A single CLI covering both the local Zotero API (Zotero 7 desktop) and the Zotero Web API, with transparent fallback.** kujenga/zotero-mcp does this, but only for MCP, not for shell use. No shell CLI provides this today.

4. **Structured, machine-readable output (JSON/JSONL) as a first-class concern.** pyzotero-cli outputs human-readable text by default; no Zotero CLI treats JSON streaming or JSONL as primary.

5. **A Rust Zotero client.** The only Rust crate (`Eonm/zotero`) is alpha-quality and unmaintained. zotero-cli would need to implement its own HTTP client layer.

6. **An ergonomic shell tool designed for piping and scripting.** Existing CLIs are designed for interactive human use, not for `jq`-compatible pipelines or shell scripting by agents.

---

## Key Findings for CLI Design

- **pyzotero is the reference spec.** Its API surface defines what the Zotero Web API supports. Use it as a capability checklist, not as a dependency.
- **Do not wrap pyzotero.** The value of a Rust CLI is zero-dependency native binary. Shelling out to Python defeats that entirely.
- **The local API (`localhost:23119`) is the fast path.** kujenga/zotero-mcp validates it works for search and metadata. Full-text will be stable in Zotero 7.1+. Design for local-first, web-fallback.
- **BetterBibTeX JSON-RPC at `localhost:23119/better-bibtex/json-rpc` is a bonus integration.** Widely used by academics; exposing cite-key lookup would differentiate from all existing tools.
- **Write support is a real gap in CLI tools.** Only BirdInTheTree/zotero-mcp (MCP) has full write. pyzotero-cli (Python) also supports writes. zotero-cli should support full CRUD from day one.
- **Output format matters more than ergonomics.** Existing tools are optimized for humans. Agent-friendliness means `--output json`, JSONL streams, exit codes, and `--quiet` flags.
- **jbaiter/zotero-cli should not be treated as prior art.** It is effectively dead code — Python 2 era, unresolved bugs since 2016.
- **MCP server space is crowded.** Do not build zotero-cli as an MCP server. Build it as a shell CLI that can be *called by* MCP servers or agents via subprocess.
- **The Rust crate ecosystem has a hole.** Publishing a high-quality `zotero-api` crate as part of zotero-cli's library layer would be a genuine contribution to the ecosystem.
- **Alfred/Raycast users query the SQLite database directly** — no API needed. This is an alternative access pattern worth supporting (read-only, offline) as a `--local-db` mode.
