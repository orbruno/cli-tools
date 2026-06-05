# R01 — Zotero Local API (localhost:23119)

**Date**: 2026-05-11
**Status**: Complete
**Feeds into**: ADR-001 (API mode selection), ADR-002 (auth strategy)

---

## Summary

Zotero exposes a local HTTP API on port 23119 when the desktop application is running, introduced in Zotero 7 beta 88. The API is a near-complete read-only mirror of the Zotero web API (v3), requires no authentication token for localhost access, and imposes no rate limits — making it the preferred transport for a local agent-friendly CLI. As of Zotero 8 (current stable), write operations are not yet supported natively; every endpoint is GET-only.

---

## Base URL and Port

Base URL: `http://localhost:23119/api/`

All requests follow the same `<userOrGroupPrefix>` convention as the web API:

- Personal library: `http://localhost:23119/api/users/0/items` (special shorthand; `0` resolves to the signed-in user's personal library)
- Personal library (explicit): `http://localhost:23119/api/users/<numericUserID>/items`
- Group library: `http://localhost:23119/api/groups/<groupID>/items`

Port configurability: The port is stored in the Zotero preference `extensions.zotero.httpServer.port` and is set to 23119 by default. The preference is technically modifiable via Zotero's advanced config editor, but there is no GUI control for it and no official documentation on changing it. The CLI should treat 23119 as the default and expose a `--port` flag for non-standard configurations.

The server is only active while Zotero desktop is running. Requests made when Zotero is closed return connection refused errors.

Prerequisite: The option "Allow other applications on this computer to communicate with Zotero" must be enabled in Zotero → Settings → Advanced.

---

## Authentication

None required for localhost access. The local API bypasses the `Zotero-API-Key` authentication used by the cloud web API. There are no API keys, OAuth tokens, or session tokens.

The Zotero Connector (browser extension) uses a different internal header (`x-zotero-connector-api-version` or `zotero-allowed-request`) for its own IPC, but these are not required for the local API REST endpoints.

Implication for the CLI: no credential management, no `.zotero-api-key` file, no token refresh logic needed. The CLI simply makes unauthenticated HTTP requests.

---

## Available Resources and Endpoints

The local API is a near-complete read-only implementation of the web API v3. The following endpoints are confirmed available. All use `GET` only.

| Resource | Endpoint pattern | Description |
|---|---|---|
| Items (all) | `/<prefix>/items` | All items in the library |
| Items (top-level) | `/<prefix>/items/top` | Top-level items only (no attachments/notes) |
| Items (trash) | `/<prefix>/items/trash` | Items in trash |
| Item (single) | `/<prefix>/items/<itemKey>` | Single item by key |
| Item children | `/<prefix>/items/<itemKey>/children` | Child items (attachments, notes) |
| Item tags | `/<prefix>/items/<itemKey>/tags` | Tags on a specific item |
| Item full-text | `/<prefix>/items/<itemKey>/fulltext` | Indexed full-text content of an item |
| Item file | `/<prefix>/items/<itemKey>/file` | Download attachment file |
| Collections (all) | `/<prefix>/collections` | All collections |
| Collections (top) | `/<prefix>/collections/top` | Top-level collections |
| Collection (single) | `/<prefix>/collections/<collKey>` | Single collection by key |
| Collection items | `/<prefix>/collections/<collKey>/items` | Items in a collection |
| Collection items (top) | `/<prefix>/collections/<collKey>/items/top` | Top-level items in a collection |
| Subcollections | `/<prefix>/collections/<collKey>/collections` | Child collections |
| Tags (all) | `/<prefix>/tags` | All tags in the library |
| Tags (filtered) | `/<prefix>/tags/<tagName>` | Items matching a specific tag |
| Saved searches | `/<prefix>/searches` | List saved searches |
| Saved search (single) | `/<prefix>/searches/<searchKey>` | Single saved search |
| Saved search results | Local API bonus — returns actual results of saved searches (not available in web API) |
| Groups | `/users/<userID>/groups` | List groups the user is a member of |
| Deleted items | `/<prefix>/deleted` | Items/collections/tags deleted since a given version |
| Item types | `/itemTypes` | All Zotero item types |
| Item fields | `/itemFields` | All item fields |
| Item type fields | `/itemTypeFields?itemType=<type>` | Fields valid for a specific item type |
| Item type creator types | `/itemTypeCreatorTypes?itemType=<type>` | Creator types for a specific item type |
| Creator fields | `/creatorFields` | All creator fields |
| Item template | `/items/new?itemType=<type>` | Empty template for a given item type |

Notes:
- Full-text endpoints (`/fulltext`) were added to the local API via PR #5004 and are available in Zotero 7+.
- The `/<prefix>/searches/<key>` endpoint is notable: the web API only stores search metadata, but the local API can execute the search and return actual results.
- Write endpoints (POST, PUT, PATCH, DELETE) are not implemented in the native local API as of Zotero 8.

---

## Pagination

The local API supports the same pagination parameters as the web API:

- `limit` — number of results per page (default 25, max 100)
- `start` — zero-based offset for pagination

Response headers:
- `Total-Results` — total number of matching records
- `Last-Modified-Version` — current library version number
- `Link` — RFC 5988 link header with `rel=first`, `rel=prev`, `rel=next`, `rel=last` when results span multiple pages

Because the local API runs in-process with no network overhead, large `limit` values (e.g., 100) are practical and significantly reduce round-trips. The API does not require pagination — it is possible to fetch all items in a single request if the library is small enough, but pagination headers are always present and should be respected for correctness.

---

## Response Format

The local API returns the same JSON envelope as web API v3. A typical item response (format=json, which is the default):

```json
[
  {
    "key": "ABCD1234",
    "version": 42,
    "library": {
      "type": "user",
      "id": 9913421,
      "name": "Orlando Bruno",
      "links": {
        "alternate": {
          "href": "https://www.zotero.org/orbruno",
          "type": "text/html"
        }
      }
    },
    "links": {
      "self": {
        "href": "https://api.zotero.org/users/9913421/items/ABCD1234",
        "type": "application/json"
      },
      "alternate": {
        "href": "https://www.zotero.org/orbruno/items/ABCD1234",
        "type": "text/html"
      }
    },
    "meta": {
      "creatorSummary": "Smith",
      "parsedDate": "2023",
      "numChildren": 1
    },
    "data": {
      "key": "ABCD1234",
      "version": 42,
      "itemType": "journalArticle",
      "title": "Example Article Title",
      "creators": [
        {
          "creatorType": "author",
          "firstName": "John",
          "lastName": "Smith"
        }
      ],
      "abstractNote": "This is the abstract.",
      "publicationTitle": "Journal of Examples",
      "volume": "10",
      "issue": "2",
      "pages": "100-120",
      "date": "2023-06-01",
      "DOI": "10.1234/example",
      "ISSN": "1234-5678",
      "url": "https://example.com/article",
      "accessDate": "2024-01-15",
      "language": "en",
      "tags": [
        { "tag": "machine-learning", "type": 0 },
        { "tag": "neural-networks", "type": 1 }
      ],
      "collections": ["COLL5678"],
      "relations": {},
      "dateAdded": "2024-01-15T10:30:00Z",
      "dateModified": "2024-03-20T14:22:00Z"
    }
  }
]
```

Tag `type`: `0` = manually assigned, `1` = automatic (from PDF metadata extraction).

The `data` object is the primary payload for the CLI to expose. The `meta.creatorSummary` and `meta.numChildren` fields are useful for display purposes without needing to parse the full `creators` array.

---

## Known Limitations vs Web API

| Dimension | Local API | Web API |
|---|---|---|
| Write operations | Not supported (GET only) | Full CRUD (POST, PUT, PATCH, DELETE) |
| Authentication | None (localhost only) | Requires Zotero-API-Key header |
| Rate limiting | None | Yes (web API imposes limits) |
| Availability | Requires Zotero desktop running | Always available (cloud) |
| Versioning (If-Match / write) | N/A | ETag-based optimistic locking required |
| Saved search execution | Supported (returns actual results) | Not supported (metadata only) |
| Streaming/WebSocket | Not available | Available at wss://stream.zotero.org |
| Groups not yet synced | Only locally synced data visible | Full cloud access regardless of sync |
| File download | Available via /file endpoint | Available but requires download token |
| Annotations | Available as child items | Available |
| Port exposure | localhost only (127.0.0.1) | HTTPS |

Additional limitations noted in community discussion:
- Versioning semantics differ: locally created items may not have incrementing version numbers assigned by the dataserver, making version-gated writes architecturally complex.
- If Zotero is not running, all requests fail immediately with connection refused — the CLI must handle this gracefully.
- Group libraries are only accessible if they have been synced locally by the desktop app.
- The local API does not implement the full-text search endpoint (`/fulltext/search`) in the same way as the web API.

---

## Official Documentation

There is no dedicated official documentation page for the local API. The authoritative sources are:

1. **Zotero Dev Mailing List announcement** — original beta announcement with overview and examples: https://groups.google.com/g/zotero-dev/c/ElvHhIFAXrY/m/fA7SKKwsAgAJ
2. **Zotero web API v3 docs** — the local API mirrors this interface: https://www.zotero.org/support/dev/web_api/v3/basics
3. **Source code** — `server_localAPI.js` in the Zotero repository: `https://github.com/zotero/zotero/blob/main/chrome/content/zotero/xpcom/localAPI/server_localAPI.js` (comments at the top of the file document behavior)
4. **Fulltext endpoint PR** — https://github.com/zotero/zotero/pull/5004
5. **Local API version handling issue** — https://github.com/zotero/zotero/issues/5011
6. **Community forum threads**: https://forums.zotero.org/discussion/116548/ and https://forums.zotero.org/discussion/129225/

The web API v3 basics page is the closest to a spec for the local API, since the local implementation was explicitly designed as a drop-in replacement.

---

## Key Findings for CLI Design

- No credential management needed. The CLI requires zero configuration for auth — just the port (default 23119).
- The `--port` flag should be a top-level global option with `ZOTERO_PORT` env var override, defaulting to 23119.
- Zotero-must-be-running is a hard prerequisite. The CLI must check connectivity on startup and emit a clear, actionable error (e.g., "Zotero is not running or the local API is not enabled. Enable it in Settings → Advanced.") with exit code 1.
- `users/0` is the canonical shorthand for the personal library in local API calls. The CLI should use this as the default library and expose `--library user:0` or `--library group:<id>` for group libraries.
- Read-only by design (for now). All CLI commands that would mutate data must route through the Zotero web API (with a key) or a third-party write add-on. The initial CLI scope should be read + export only.
- No rate limiting means aggressive parallelism is safe. Fetching items, children, full-text, and formatted citations can be done in parallel without throttling.
- Pagination is real. The local API still enforces limit/start — the CLI must loop over pages until `Total-Results` is exhausted, or provide a `--limit` flag for bounded queries.
- `format=json` is the default and the right choice for machine consumption. `include=bib` adds formatted citation strings inline (useful for export commands).
- Saved search execution is a local API exclusive. The CLI can run saved searches by key and return their current results — this is not possible with the web API alone.
- File attachment downloads work via `GET /items/<key>/file`. Since the local API serves local files directly, no signed URL or download token is needed — unlike the web API.
- The `Zotero-API-Version: 3` header should be sent on all requests as a best practice to ensure v3 response semantics, even though the local API may not strictly enforce it.
- No WebSocket/event endpoint exists in the local API. Real-time change detection is not available; polling is the only option for reactive workflows.
- Tag type discrimination matters: type `0` = user tags, type `1` = automatic tags. CLI tag filters should support filtering by type.
