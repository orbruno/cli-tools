# R02 — Zotero Web API (api.zotero.org)

**Date**: 2026-05-11
**Status**: Complete
**Feeds into**: ADR-001 (API mode selection), ADR-002 (auth strategy)

---

## Summary

The Zotero Web API v3 is a REST API hosted at `https://api.zotero.org` that exposes all of a user's or group's library data (items, collections, tags, saved searches, attachments, full-text content) over HTTPS. Authentication is via an API key (sent in a request header), and the API uses monotonically increasing integer version numbers on every library and object to support optimistic-concurrency writes and incremental sync. Export is available in 14+ bibliographic formats including BibTeX, RIS, and CSL-JSON.

---

## Base URL Structure

All requests go to `https://api.zotero.org`. HTTPS is required; HTTP is not supported.

The path prefix (referred to in docs as `<userOrGroupPrefix>`) is one of:

```
/users/<userID>/...       # personal library
/groups/<groupID>/...     # group library
```

`userID` and `groupID` are numeric identifiers. The user's own `userID` can be retrieved from `/keys/<apiKey>`.

### Full URL examples

```
https://api.zotero.org/users/475425/items
https://api.zotero.org/users/475425/items/X42A7DEE
https://api.zotero.org/groups/12345/collections
```

---

## Authentication

### Methods (in preference order)

1. **`Zotero-API-Key` header** (recommended):
   ```
   Zotero-API-Key: P9NiFoyLeZu2bZNvvuQPDWsd
   ```
2. **`Authorization: Bearer` header**:
   ```
   Authorization: Bearer P9NiFoyLeZu2bZNvvuQPDWsd
   ```
3. **`key` query parameter** (discouraged — breaks URL reuse from `Link` headers):
   ```
   ?key=P9NiFoyLeZu2bZNvvuQPDWsd
   ```

Public libraries can be read without any authentication.

### Obtaining an API key

Two paths:
- **Manual**: User creates a key at `https://www.zotero.org/settings/keys`
- **OAuth 1.0a**: Three-legged flow for third-party apps
  - Request temporary credentials: `POST https://www.zotero.org/oauth/request`
  - User authorises: `https://www.zotero.org/oauth/authorize`
  - Exchange for access token: `POST https://www.zotero.org/oauth/access`
  - App must first register at `/oauth/apps` to get client key + secret

### OAuth permission scopes

- `library_access` — read personal library items
- `notes_access` — read personal notes
- `write_access` — write to personal library
- `all_groups` — group access (none / read / write)
- `identity=1` — retrieve user identity only (no key created)

Keys are valid indefinitely until manually revoked.

---

## Main Resources and Endpoints

All paths are relative to `https://api.zotero.org<userOrGroupPrefix>`.

| Resource | Endpoint pattern | Methods | Notes |
|---|---|---|---|
| Items (all) | `/items` | GET, POST | Excludes trash by default |
| Items (top-level) | `/items/top` | GET | No child items |
| Item (single) | `/items/<itemKey>` | GET, PUT, PATCH, DELETE | |
| Item children | `/items/<itemKey>/children` | GET | Notes + attachments |
| Trashed items | `/items/trash` | GET | |
| My Publications | `/publications/items` | GET | User-only |
| Collection items | `/collections/<collKey>/items` | GET | |
| Collection top items | `/collections/<collKey>/items/top` | GET | |
| Collections (all) | `/collections` | GET, POST | |
| Collections (top) | `/collections/top` | GET | Root level only |
| Collection (single) | `/collections/<collKey>` | GET, PUT, PATCH, DELETE | |
| Subcollections | `/collections/<collKey>/collections` | GET | |
| Tags (all) | `/tags` | GET, DELETE | |
| Tag (by name) | `/tags/<url+encoded+tag>` | GET | |
| Item tags | `/items/<itemKey>/tags` | GET | |
| Collection tags | `/collections/<collKey>/tags` | GET | |
| Searches | `/searches` | GET, POST | Saved searches (metadata only — not live results) |
| Search (single) | `/searches/<searchKey>` | DELETE | |
| Item full-text | `/items/<itemKey>/fulltext` | GET, PUT | Indexed full-text content |
| Item file | `/items/<itemKey>/file` | GET | Download attachment file |
| Item file upload | `/items/<itemKey>/file` | POST, PATCH | Multi-step upload process |
| Groups | `/users/<userID>/groups` | GET | Groups accessible to key |
| API key info | `/keys/<key>` | GET, DELETE | Key metadata + permissions |

### Write operations summary

- **POST** — create new objects (accepts array of up to 50)
- **PUT** — replace entire object (must send full editable JSON)
- **PATCH** — update specific fields only (unspecified fields unchanged)
- **DELETE** — single object via path; multi-delete via `?itemKey=k1,k2` (up to 50)

---

## Item Type System

The complete set of 40 item types (from `GET https://api.zotero.org/schema`):

annotation, artwork, attachment, audioRecording, bill, blogPost, book, bookSection, case, computerProgram, conferencePaper, dataset, dictionaryEntry, document, email, encyclopediaArticle, film, forumPost, hearing, instantMessage, interview, journalArticle, letter, magazineArticle, manuscript, map, newspaperArticle, note, patent, podcast, preprint, presentation, radioBroadcast, report, standard, statute, thesis, tvBroadcast, videoRecording, webpage

### Getting a template for a new item

```
GET /items/new?itemType=book
GET /items/new?itemType=attachment&linkMode=imported_file
```

Returns a pre-populated JSON template with all valid fields for that type. Recommended workflow before creating items.

The full machine-readable schema (all types, fields, localised labels) is at:
```
GET https://api.zotero.org/schema
```

---

## Typical Item JSON Response

A single-item response (`GET /users/<id>/items/<key>?v=3`) returns:

```json
{
  "key": "X42A7DEE",
  "version": 1,
  "library": {
    "type": "user",
    "id": 475425,
    "name": "Z public library",
    "links": { "alternate": { "href": "...", "type": "text/html" } }
  },
  "links": {
    "self": { "href": "https://api.zotero.org/users/475425/items/X42A7DEE", "type": "application/json" },
    "alternate": { "href": "https://www.zotero.org/users/475425/items/X42A7DEE", "type": "text/html" }
  },
  "meta": {
    "creatorSummary": "Institute of Physics (Great Britain)",
    "parsedDate": "1993",
    "numChildren": 0
  },
  "data": {
    "key": "X42A7DEE",
    "version": 1,
    "itemType": "book",
    "title": "Electron Microscopy and Analysis 1993...",
    "creators": [
      { "creatorType": "author", "name": "Institute of Physics (Great Britain)" }
    ],
    "abstractNote": "",
    "series": "Institute of Physics conference series, no. 138",
    "seriesNumber": "",
    "volume": "",
    "numberOfVolumes": "",
    "edition": "",
    "place": "Bristol, UK",
    "publisher": "Institute of Physics Pub",
    "date": "1993",
    "numPages": "546",
    "language": "",
    "ISBN": "0750303212",
    "shortTitle": "",
    "url": "",
    "accessDate": "",
    "archive": "",
    "archiveLocation": "",
    "libraryCatalog": "",
    "callNumber": "",
    "rights": "",
    "extra": "",
    "tags": [
      { "tag": "Analysis" },
      { "tag": "Electron microscopy" }
    ],
    "collections": ["COLLECTION_KEY_1"],
    "relations": {
      "owl:sameAs": "http://zotero.org/groups/..."
    },
    "dateAdded": "2011-01-13T03:37:29Z",
    "dateModified": "2011-01-13T03:37:29Z"
  }
}
```

Multi-item responses return an array of these objects.

---

## Pagination

Multi-object endpoints return at most 100 items per request.

| Mechanism | Detail |
|---|---|
| `limit` param | 1–100, default 25 |
| `start` param | Zero-based offset, default 0 |
| `Total-Results` response header | Total count of matching objects |
| `Link` response header | RFC 5988 links: `rel=first`, `rel=prev`, `rel=next`, `rel=last` |

Pagination example response header:
```
Total-Results: 847
Link: <https://api.zotero.org/users/475425/items?start=25&limit=25>; rel="next",
      <https://api.zotero.org/users/475425/items?start=825&limit=25>; rel="last"
```

For syncing, `format=versions` returns an unbounded key→version map (ignores pagination) suited for determining which objects need fetching.

---

## Search and Filter Parameters

Applies to multi-item GET requests:

| Parameter | Values | Default | Notes |
|---|---|---|---|
| `q` | string | — | Quick search over titles + creators |
| `qmode` | `titleCreatorYear`, `everything` | `titleCreatorYear` | `everything` includes full-text |
| `itemType` | Boolean syntax | — | e.g. `book || journalArticle`, `-attachment` |
| `tag` | Boolean syntax | — | e.g. `tag1 && tag2`, `-unwanted` |
| `itemKey` | comma-separated keys | — | Fetch up to 50 specific items |
| `since` | library version int | 0 | Only objects modified after this version |
| `includeTrashed` | `0` or `1` | `0` | Include trash in results |
| `sort` | field name | `dateModified` | |
| `direction` | `asc`, `desc` | varies | |
| `limit` | 1–100 | 25 | |
| `start` | integer | 0 | |

---

## Rate Limits

Zotero does not publish specific numerical thresholds (confirmed by Zotero developer Dan Stillman on forums). Behaviour:

- **`Backoff: <seconds>` response header** — server is under load; pause all requests for the indicated number of seconds before resuming
- **`429 Too Many Requests`** — rate limit exceeded; honour `Retry-After: <seconds>` if present, otherwise use exponential backoff
- **Concurrency guidance**: no more than 4 concurrent requests

CLI design implication: implement automatic retry with backoff; respect both `Backoff` and `Retry-After` headers.

---

## Version Headers

Zotero uses monotonically increasing integer version numbers on every library and every object. They are not guaranteed to be sequential.

| Header | Direction | Purpose |
|---|---|---|
| `Zotero-API-Version: 3` | Request | Declare API version. Required. Can also use `?v=3` query param. |
| `Last-Modified-Version: <n>` | Response | Current version of the library (multi-object) or the object (single-object) |
| `If-Modified-Since-Version: <n>` | Request | GET only; returns `304 Not Modified` if no changes since version `n` |
| `If-Unmodified-Since-Version: <n>` | Request | **Required for all write ops on existing objects**; returns `412 Precondition Failed` if modified since `n` |
| `Zotero-Write-Token: <32-char>` | Request | Client-generated idempotency token (optional when using version headers); cached 12 hours; `412` on duplicate |

The `version` field inside the `data` object of a JSON payload can substitute for `If-Unmodified-Since-Version` on a per-object basis when doing bulk writes.

### Write operation version requirements

- Every write on an existing object must include `If-Unmodified-Since-Version` or a `version` property in the JSON
- Missing version header → `428 Precondition Required`
- Version mismatch (object was modified remotely) → `412 Precondition Failed`
- Library locked (concurrent sync in progress) → `409 Conflict`

---

## Export Formats

Set via `format=<format>` query parameter.

### Response envelope formats

| Format | Description |
|---|---|
| `json` | Default; JSON objects with `data`, `meta`, `links` envelope |
| `atom` | Atom feed |
| `bib` | Formatted bibliography as XHTML (use `style` param for CSL style) |
| `keys` | Newline-separated list of object keys only |
| `versions` | JSON map of `{ key: version }` — no pagination limit |

### Bibliographic export formats (items only, via `format=<fmt>`)

| Format | Description |
|---|---|
| `bibtex` | BibTeX |
| `biblatex` | BibLaTeX |
| `csljson` | Citation Style Language JSON |
| `ris` | RIS |
| `mods` | MODS XML |
| `tei` | Text Encoding Initiative XML |
| `rdf_dc` | Dublin Core RDF |
| `rdf_bibliontology` | Bibliographic Ontology RDF |
| `rdf_zotero` | Zotero RDF |
| `csv` | CSV |
| `refer` | Refer/BibIX |
| `bookmarks` | Netscape Bookmark File Format |
| `coins` | COinS |
| `wikipedia` | Wikipedia Citation Templates |

The `include` parameter (for `format=json`) allows embedding additional representations inline: `include=data,bib,citation`. The `style` parameter (default `chicago-note-bibliography`) selects the CSL style for `bib` and `citation` formats.

---

## Library Versioning / Sync

Every library has a single version number. Every object within the library has its own version number. When any object is written, its version is set to the new library version.

### Efficient sync pattern

1. Store the last known `libraryVersion` locally
2. `GET /items?since=<libraryVersion>&format=versions` — returns `{ key: version }` map of all changed items (no pagination limit)
3. Fetch only the items whose version differs from local cache
4. `GET /items?since=<libraryVersion>&format=versions&includeTrashed=1` for deletions (check `Last-Modified-Version` on deleted-objects endpoint)
5. Update local `libraryVersion` to the `Last-Modified-Version` from the response

### Conflict resolution

- Local client records "pristine" JSON from last API response per object
- On sync, compare local edits against pristine baseline and remote version
- Auto-merge non-conflicting field changes; surface genuine conflicts to user
- On `412`: re-fetch the object, re-apply local changes, re-submit

### Key version-related status codes

| Code | Meaning |
|---|---|
| `304` | Not Modified (If-Modified-Since-Version matched) |
| `409` | Library locked — another sync in progress |
| `412` | Precondition Failed — version mismatch on write |
| `428` | Precondition Required — write attempted without version header |

---

## Full-Text Content

| Operation | Endpoint | Method |
|---|---|---|
| Get indexed full text | `/items/<itemKey>/fulltext` | GET |
| Set/update full text | `/items/<itemKey>/fulltext` | PUT |
| List items with changed full text | `/fulltext?since=<version>` | GET |

`qmode=everything` on item searches includes full-text content in the `q` search.

---

## File Attachments

Attachment items have a `linkMode` field: `imported_file`, `imported_url`, `linked_file`, or `linked_url`.

Upload process (4 steps):
1. Create attachment item: `POST /items` with `itemType=attachment`
2. Authorise upload: `POST /items/<key>/file` with `md5`, `filename`, `filesize`, `mtime`; use `If-None-Match: *` for new files, `If-Match: <md5>` for updates
3. Upload file to the S3 URL returned in step 2
4. Register completion: `POST /items/<key>/file` with `upload=<uploadKey>`

Partial (binary diff) upload via `PATCH /items/<key>/file` using xdelta/vcdiff/bsdiff.

Download: `GET /items/<key>/file` — returns redirect to S3.

---

## Key Findings for CLI Design

- **Single API key is sufficient** for all personal library operations; OAuth only needed for multi-user apps. For a CLI, a stored API key via `Zotero-API-Key` header is the right choice.
- **`userID` must be discovered**: retrieve it from `GET /keys/<apiKey>` at startup; store in config.
- **Every write requires a version**: reads must always capture `Last-Modified-Version` and pass it back as `If-Unmodified-Since-Version`. The CLI must maintain this version locally for any mutating command.
- **`--dry-run` must skip all POST/PUT/PATCH/DELETE calls** and still read templates/validate JSON locally.
- **`--yes` on deletes** is essential: `DELETE` is irreversible (no recycle bin for API deletes, though items go to trash first if using `/items/<key>` single-delete). The multi-delete (`?itemKey=...`) bypasses trash directly.
- **Pagination is offset-based** (`start` + `limit`), not cursor-based — straightforward to implement but requires looping. For large libraries, prefer `format=versions` first to enumerate changed keys, then fetch in batches of 50 with `itemKey=k1,k2,...`.
- **Rate limits are soft**: no published numbers; implement exponential backoff on `429` and honour `Backoff` header. Cap concurrency at 4.
- **Export format as a first-class flag**: `--format bibtex|ris|csljson|...` maps directly to the `format=` query parameter. No local conversion needed.
- **`Zotero-API-Version: 3` header is required** on every request. Hard-code this in the HTTP client layer.
- **Item template endpoint** (`/items/new?itemType=<type>`) is the canonical way to construct new item payloads — the CLI should use this before any `create` command rather than maintaining its own field lists.
- **Group libraries** share the same API surface but use `/groups/<groupID>/` prefix. The CLI should support both via a `--library user|group:<id>` flag or config.
- **Full-text search** requires `qmode=everything` — document this limitation; `q` alone only searches title/creator/year.
- **`format=versions`** is critical for efficient bulk-sync workflows: it returns all key→version pairs with no pagination, enabling minimal fetch strategies.
- **`409 Conflict`** during write means the library is mid-sync; back off and retry rather than treating it as a user error.

---

## Sources

- [Zotero Web API v3 Basics](https://www.zotero.org/support/dev/web_api/v3/basics)
- [Zotero Web API v3 Write Requests](https://www.zotero.org/support/dev/web_api/v3/write_requests)
- [Zotero Web API v3 Syncing](https://www.zotero.org/support/dev/web_api/v3/syncing)
- [Zotero Web API v3 Types and Fields](https://www.zotero.org/support/dev/web_api/v3/types_and_fields)
- [Zotero Web API v3 File Upload](https://www.zotero.org/support/dev/web_api/v3/file_upload)
- [Zotero Web API v3 OAuth](https://www.zotero.org/support/dev/web_api/v3/oauth)
- [Zotero API Schema](https://api.zotero.org/schema)
- [Zotero Forums — API rate limit](https://forums.zotero.org/discussion/60190/api-rate-limit)
- [Example item JSON (Gist)](https://gist.github.com/f1030b9609aadc51ddec)
