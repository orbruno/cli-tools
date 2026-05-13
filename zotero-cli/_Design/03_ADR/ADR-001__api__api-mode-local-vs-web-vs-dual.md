# API Mode — Local vs Web vs Dual

**Version**: 1.0
**Created**: 2026-05-11
**Author**: Orlando Bruno
**Status**: Draft
**Area**: api
**Related Documents**: [R01 — Zotero Local API](../02_Research/R01_Zotero-Local-API.md), [R02 — Zotero Web API](../02_Research/R02_Zotero-Web-API.md), [PRD](../01_PRD/prd.md)

---

## Executive Summary

The Zotero CLI must communicate with two distinct API surfaces: the local REST API (`localhost:23119`, GET-only, no auth, requires Zotero desktop running) and the web API (`api.zotero.org`, full CRUD, requires API key). This ADR decides how the CLI selects and switches between them. The chosen approach is **dual-mode with automatic routing**: reads route to the local API when Zotero is running, writes always route to the web API, and the user can force a mode explicitly via `--mode` or `ZOTERO_MODE` env var. This gives the fastest reads with full write coverage, at the cost of requiring web API credentials for any write operation.

---

## 1. Problem Statement

### Context

The Zotero CLI has two API surfaces available (as documented in R01 and R02):

**Local API** (`localhost:23119`):
- GET-only as of Zotero 8 — no write operations
- No authentication required
- Only accessible when Zotero desktop is running
- Sub-millisecond round-trip for local reads
- Can execute saved searches (web API cannot)
- `users/0` shorthand for the authenticated user's library

**Web API** (`api.zotero.org`):
- Full CRUD — list, get, create, update, delete
- Requires `ZOTERO_API_KEY` and `ZOTERO_USER_ID`
- All writes require `If-Unmodified-Since-Version` header (version tracking)
- Rate limiting: honour `Backoff` / `Retry-After` headers; cap at 4 concurrent requests
- Accessible without Zotero desktop running

The CLI's primary use case is agent-driven literature research: agents read items, then write updated metadata, annotations, and tags. This requires both APIs.

### Desired Outcome

A routing strategy that:
- Gives the fastest possible reads (local when available)
- Covers full CRUD (web for writes)
- Fails clearly when a required API is unavailable
- Is transparent to the agent — the agent does not need to know which API mode is active
- Is overridable for testing, scripting, and CI environments where Zotero desktop may not be running

---

## 2. Architecture Overview

```mermaid
flowchart TD
    CMD["CLI Command"] --> ROUTER["API Router"]

    ROUTER -->|"read operation\n+ Zotero running"| LOCAL["Local API\nlocalhost:23119\nno auth"]
    ROUTER -->|"write operation\nor --mode web"| WEB["Web API\napi.zotero.org\nAPI key required"]
    ROUTER -->|"Zotero not running\n+ read + --mode auto"| WEB

    LOCAL -->|"JSON response"| OUT["stdout JSON"]
    WEB -->|"JSON response"| OUT

    ROUTER -->|"write + no API key"| ERR["stderr JSON error\nexit 3"]
    ROUTER -->|"Zotero not running\n+ --mode local"| ERR2["stderr JSON error\nexit 4\n'Start Zotero or use --mode web'"]

    style CMD fill:#6366f1,color:#fff
    style ROUTER fill:#0f172a,color:#fff
    style ERR fill:#dc2626,color:#fff
    style ERR2 fill:#dc2626,color:#fff
```

---

## 3. Options Considered

### Option A: Local-only

All operations go through the local API. No web API credentials required.

**Pros**:
- Zero configuration — no API key, no user ID
- Fastest reads — local loopback, no network latency
- No rate limiting concerns

**Cons**:
- GET-only — no write operations possible. This eliminates the core use case (agents updating metadata, adding annotations, tagging items)
- Requires Zotero desktop to be running; breaks in CI/headless environments
- No usable in web-only scenarios (e.g., remote server scripting)

**Verdict**: Eliminates writes. Unacceptable for the stated goals.

### Option B: Web-only

All operations go through the web API. Local API is never used.

**Pros**:
- Full CRUD coverage
- Works without Zotero desktop running
- Single API surface — simpler implementation
- Consistent behaviour across all environments

**Cons**:
- Requires `ZOTERO_API_KEY` and `ZOTERO_USER_ID` for every operation, including reads
- Slower reads than local API (network round-trip vs loopback)
- Cannot execute saved searches (local API exclusive feature)
- Rate limiting applies even to read-heavy agent workflows

**Verdict**: Workable but suboptimal for the primary use case (agent running on same machine as Zotero desktop).

### Option C: Dual-mode with automatic routing ✅

Reads route to the local API when Zotero is running; writes always route to the web API. The user can override with `--mode local | web | auto` (or `ZOTERO_MODE` env var). Default: `auto`.

**Auto-routing rules**:
1. If operation is a **write** → always use web API (web credentials required)
2. If operation is a **read** and `--mode auto`:
   - Probe local API (one HEAD request to `localhost:23119/api/users/0/items?limit=1`)
   - If local available → use local
   - If local unavailable → fall back to web API (web credentials required)
3. If `--mode local` → always use local; error if Zotero not running
4. If `--mode web` → always use web API

**Pros**:
- Fastest reads when Zotero is running (the expected primary environment)
- Full write coverage via web API
- Degrades gracefully to web-only when Zotero is not running
- Transparent to agents — same commands, same JSON output regardless of mode
- Overridable for CI/testing via `--mode web` and env var

**Cons**:
- Write operations require web API credentials even on a local machine
- Dual implementation surface — two API clients to maintain
- The local-probe adds ~1ms overhead on first read in auto mode (mitigated by caching probe result for the session)

---

## 4. Chosen Solution

**Decision**: Option C — Dual-mode with automatic routing

**Rationale**:
- The primary use case is agent-driven metadata enrichment: read items → update them. This requires both read speed (local) and write coverage (web). Option A cannot write; Option B misses the local speed advantage.
- Auto-routing makes the CLI transparent to agents: they call `items get` and `items update` without knowing or caring which API is active. The router handles the dispatch.
- The web API write requirement is not a constraint — web credentials are already required for any modification of the Zotero library from an external tool.
- `--mode web` provides a clean escape hatch for CI, remote environments, and testing.

---

## 5. Implementation Specification

### Components

| Component | Responsibility | Technology |
|-----------|---------------|------------|
| `src/api/mod.rs` | API router — dispatches to local or web client | Rust |
| `src/api/local.rs` | Local API client — `localhost:23119` | `reqwest` (blocking) |
| `src/api/web.rs` | Web API client — `api.zotero.org` | `reqwest` (blocking) |
| `src/api/probe.rs` | Local availability probe — one HEAD request, result cached per session | `reqwest` (blocking) |
| `src/config.rs` | Reads `ZOTERO_API_KEY`, `ZOTERO_USER_ID`, `ZOTERO_PORT`, `ZOTERO_MODE` | Rust env |

### Key Interfaces

```rust
pub enum ApiMode { Auto, Local, Web }

pub struct ApiRouter {
    mode: ApiMode,
    local: LocalClient,   // only initialised if mode != Web
    web: Option<WebClient>, // only initialised if credentials present
}

impl ApiRouter {
    pub fn dispatch_read(&self, req: ZoteroRequest) -> anyhow::Result<serde_json::Value>
    pub fn dispatch_write(&self, req: ZoteroRequest) -> anyhow::Result<serde_json::Value>
}
```

### Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `ZOTERO_API_KEY` | — | Web API authentication |
| `ZOTERO_USER_ID` | — | Zotero user ID (fetched from `/keys/<key>` if absent) |
| `ZOTERO_PORT` | `23119` | Local API port |
| `ZOTERO_MODE` | `auto` | Force `local`, `web`, or `auto` routing |

### CLI Flags

```
Global flags added to the Clap root:
  --mode <local|web|auto>    API routing mode [default: auto] [env: ZOTERO_MODE]
  --port <PORT>              Local API port [default: 23119] [env: ZOTERO_PORT]
```

### Error Handling

| Scenario | Exit Code | stderr JSON |
|----------|-----------|-------------|
| Write attempted, no `ZOTERO_API_KEY` | 3 | `{"error": "write requires web API", "suggestion": "set ZOTERO_API_KEY"}` |
| `--mode local`, Zotero not running | 4 | `{"error": "Zotero not running", "suggestion": "start Zotero or use --mode web"}` |
| Web API returns 412 (version conflict) | 4 | `{"error": "version conflict", "suggestion": "re-fetch item and retry"}` |
| Web API returns 429 (rate limit) | 4 | `{"error": "rate limited", "retry_after": N}` |

---

## 6. Performance & Cost

| Metric | Expected | Target |
|--------|----------|--------|
| Local read round-trip (loopback) | < 5ms | < 10ms |
| Web read round-trip (network) | 50–200ms | < 500ms |
| Local availability probe overhead | ~1ms, cached per session | < 5ms |
| Write operation (web, with version fetch) | 100–400ms | < 1s |
| Rate limit cap (web API) | 4 concurrent requests | Honour `Backoff` header |

---

## 7. Quality Assurance & Validation

### Success Metrics

- [ ] `zotero-cli items list` succeeds with local API when Zotero is running (verified by response in < 10ms)
- [ ] `zotero-cli items list` falls back to web API and succeeds when Zotero is not running (auto mode)
- [ ] `zotero-cli items update` always uses web API regardless of `--mode auto`
- [ ] Missing `ZOTERO_API_KEY` on a write exits 3 with JSON on stderr
- [ ] `--mode local` with Zotero not running exits 4 with actionable JSON on stderr

### Testing Strategy

- **Unit tests**: API router dispatch logic — mock both clients; assert correct routing per (mode, operation_type) pair
- **Integration tests**: Real local API probe against a running Zotero instance (dev environment only)
- **Contract tests**: Snapshot JSON responses from both APIs for key endpoints — catch schema drift

---

## 8. Risks & Mitigation

| Risk | Impact | Likelihood | Mitigation |
|------|--------|------------|------------|
| Local API breaks in a future Zotero version | Reads fall back silently to web API | Low | Probe error surfaced clearly; `--mode local` exits 4 so breakage is detectable |
| Web API version conflict (412) on concurrent agent writes | Write fails with confusing error | Medium | Structured 412 error with `suggestion: "re-fetch and retry"`; implement auto-retry with backoff in v1.1 |
| `ZOTERO_USER_ID` not set — user unaware they need it | All web API calls fail | Medium | Auto-fetch from `/keys/<apiKey>` on first web API call; cache in config |
| Zotero local API port changes from 23119 | Local probe fails silently | Low | `ZOTERO_PORT` env var + `--port` flag; clear error message on connection refused |

---

## 9. Implementation Roadmap

### Phase 1: Local read client
- [ ] Implement `LocalClient` with `reqwest` blocking HTTP
- [ ] Add availability probe with session-scoped caching
- [ ] Add `--port` and `ZOTERO_PORT` support
- [ ] Implement `users/0` shorthand resolution

### Phase 2: Web API client
- [ ] Implement `WebClient` with `reqwest` blocking HTTP
- [ ] Add `ZOTERO_API_KEY` and `ZOTERO_USER_ID` env var resolution
- [ ] Implement auto-fetch of user ID from `/keys/<apiKey>` when `ZOTERO_USER_ID` not set
- [ ] Add `If-Unmodified-Since-Version` header management for writes

### Phase 3: Router
- [ ] Implement `ApiRouter` with `dispatch_read` and `dispatch_write`
- [ ] Wire `--mode` global flag and `ZOTERO_MODE` env var
- [ ] Implement all error cases with structured JSON on stderr

---

## 10. Decision Log

| Date | Decision | Rationale |
|------|----------|-----------|
| 2026-05-11 | Dual-mode with auto-routing chosen | Only option that satisfies both fast reads and full write coverage; transparent to agents |

---

## 11. Success Criteria

- [ ] Agent completes a read → write cycle without specifying `--mode` explicitly
- [ ] `--mode web` works in a headless CI environment with no Zotero desktop
- [ ] All API errors produce structured JSON on stderr with actionable `suggestion` field
- [ ] `zotero-cli items list | jq .` succeeds with zero ANSI contamination in both modes

---

## 12. Related Documents

- [R01 — Zotero Local API](../02_Research/R01_Zotero-Local-API.md)
- [R02 — Zotero Web API](../02_Research/R02_Zotero-Web-API.md)
- [PRD — Zotero CLI](../01_PRD/prd.md)

---

**Last Updated**: 2026-05-11 by Orlando Bruno
