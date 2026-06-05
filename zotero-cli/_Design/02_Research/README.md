# Research

Exploration and context-gathering documents for the Zotero CLI.

## Documents

| # | Topic | Date | Status |
|---|-------|------|--------|
| [R01](./R01_Zotero-Local-API.md) | Zotero Local API (localhost:23119) | 2026-05-11 | Complete |
| [R02](./R02_Zotero-Web-API.md) | Zotero Web API (api.zotero.org) | 2026-05-11 | Complete |
| [R03](./R03_Existing-Ecosystem.md) | Existing Tooling Ecosystem | 2026-05-11 | Complete |

## Key Findings Summary

**Local API (R01)**
- GET-only (no writes), no authentication required
- Active only when Zotero desktop is running; fails with clear error otherwise
- `users/0` shorthand for the default local library
- Port 23119, configurable via `extensions.zotero.httpServer.port`
- Can execute saved searches (web API cannot)
- `Zotero-API-Version: 3` header required

**Web API (R02)**
- Base: `https://api.zotero.org/users/<id>/` or `/groups/<id>/`
- Auth: `Zotero-API-Key` header (indefinitely valid)
- All writes require `If-Unmodified-Since-Version` header (428/412 on missing/mismatch)
- Pagination: offset-based (`start` + `limit` 1–100), `Link` + `Total-Results` headers
- 40 item types, 14 export formats (BibTeX, RIS, etc.)
- No published rate limit; honour `Backoff` / `Retry-After` headers; cap at 4 concurrent requests

**Ecosystem (R03)**
- pyzotero — canonical Python library, actively maintained, library-only
- pyzotero-cli — most complete Python CLI, AI-agent-oriented, active
- No production Rust client exists (two stale/alpha crates from 2020)
- 6 community MCP servers exist, all Python-based with runtime dependencies
- **Gap**: native Rust binary, zero runtime, JSON-first stdout, CRUD over both APIs, pipe-friendly

## Cross-References

- R01 → feeds ADR-001 (local vs web API mode), ADR-002 (auth — no auth for local)
- R02 → feeds ADR-001 (web API mode), ADR-002 (API key auth), ADR versioning strategy
- R03 → feeds PRD differentiation section, ADR-001 (why not Python/MCP)

## Naming Convention

`RNN_Topic-Name.md` — Sequential number prefix, kebab-case title.

---

Last Updated: 2026-05-11
