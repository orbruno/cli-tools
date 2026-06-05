---
type: memory
memory_subtype: structural
retrieval_pattern: fast_fetch
id: overview-cli-tools
domain: CLI Tools
scope: project
created: 2026-05-13
author: Orlando Bruno
tags: [cli, tools, python, pdf, ai, media, research, data]
---

# CLI Tools

## Purpose
A collection of custom command-line tools built for personal and professional use across AI, media generation, document processing, and development workflows. Each tool is self-contained with its own dependencies and is invoked via `uv run <command>` from its directory (or globally if installed). An agent enters this folder when it needs to find, use, or extend a CLI utility.

## Scope
**What belongs here**: Custom CLI tools built by Orlando Bruno. Each tool lives in its own subdirectory with a `pyproject.toml`, README, and optional `_Design/` folder. Tools may be Python (uv-managed) or other languages.

**What does NOT belong here**: Scripts that belong to a specific project (those live inside that project), configuration files, one-off utilities without packaging, or tools managed by system package managers.

## Contents

| Path | What it answers | Status |
|------|-----------------|--------|
| `paperwork-cli/` | How do I generate a formatted PDF document (CV, cover letter, legal letter, etc.) from structured YAML data? | Active |
| `mdconvert-cli/` | How do I convert a Markdown file to a PDF or DOCX document? | Active |
| `definition-extractor-cli/` | How do I extract structured definitions from PDFs using AI? | Active |
| `transcribe-cli/` | How do I transcribe an audio file to text (with timestamps/SRT)? | Active |
| `genvid-cli/` | How do I generate a video from a text prompt or image using Kling or Veo? | Active |
| `imagen-cli/` | How do I generate or edit an image using Google Gemini Image models? | Active |
| `web-scraper-cli/` | How do I scrape files from a JavaScript-heavy page or SPA? | Active |
| `duplicate-finder-cli/` | How do I find and manage duplicate files across directories? | Active |
| `qr-gen-cli/` | How do I generate a branded QR code with custom colors or logo? | Active |
| `code-viz-cli/` | How do I visualise Python codebase dependencies as a Mermaid diagram? | Active |
| `dbt-cli/` | How do I run dbt in a Docker environment with Postgres and BigQuery adapters? | Active |
| `zotero-cli/` | How do I give AI agents programmatic access to a Zotero library? | Draft |
| `README.md` | High-level index of all tools with quick-start commands | Active |

## Tool Reference

| Tool | Command | What it does |
|------|---------|--------------|
| `paperwork-cli` | `uv run paperwork` | Generates formatted PDFs (CVs, cover letters, legal letters, any document) from structured YAML using Jinja2 templates and WeasyPrint. Supports multiple templates, layout variables, and per-job YAML files. |
| `mdconvert-cli` | `mdconvert` / `md2pdf` | Converts any Markdown file to PDF (WeasyPrint) or DOCX (Pandoc). General-purpose document conversion — not template-aware. |
| `definition-extractor-cli` | `defextract` | Extracts structured definitions from PDF documents using YAML-configured concepts, sentence-transformers for semantic matching, and BAML + Gemini for LLM extraction. |
| `transcribe-cli` | `transcribe` | Transcribes audio files (local or GCS) to text, SRT subtitles, or JSON using Google Cloud Speech-to-Text v2 with Chirp models. Supports automatic language detection. |
| `genvid-cli` | `genvid` | Generates AI videos via Kling 3.0 (fal.ai) or Google Veo 3.1. Supports text-to-video, image-to-video, multi-shot storyboards, and 4K output. |
| `imagen-cli` | `genimg` | Generates and edits images using Google Gemini Image models. Supports text-to-image, reference-guided editing, inpainting, and outpainting. |
| `web-scraper-cli` | `webscrape` | Scrapes and downloads files from JavaScript-heavy pages using Puppeteer (headless Chrome). Captures signed URLs from network requests — for SPAs where curl/wget fail. |
| `duplicate-finder-cli` | `dupfind` | Finds duplicate files in a directory tree using SHA256 hashing. |
| `qr-gen-cli` | `qrgen` | Generates QR codes with custom foreground/background colors and optional logo overlay. |
| `code-viz-cli` | `code-viz` | Analyses a Python codebase and generates a Mermaid dependency diagram showing module relationships. |
| `dbt-cli` | `uv run dbt` | Minimal dbt environment (dbt-core + dbt-postgres + dbt-bigquery) packaged for Docker use. Not a custom CLI — a reproducible dbt runtime. |
| `zotero-cli` | _(planned)_ | Agent-friendly CLI for Zotero: CRUD on library items, metadata enrichment, tagging, and PDF annotation. Planned as a Rust binary. In design phase. |

## Navigation
- Parent: `../` (Software-Dev)
- Related: `~/Documents/Areas/Professional/Career-Development/` — uses `paperwork-cli` for CV and cover letter generation
- Related: `~/Documents/Library/20-Guides/` — usage guides for individual tools may live there
- Artifacts: `zotero-cli/_Design/` — SDD design artifacts for the in-progress Zotero CLI

## For Agents
- **Start with this file** to identify which tool handles the task — the Tool Reference table maps task type to command.
- **If you need to generate a formatted PDF document** (CV, cover letter, legal letter, invoice, or any template-driven document): go to `paperwork-cli/` — run `uv run paperwork templates list` to see available templates, then `uv run paperwork spec --template <slug>` for field constraints.
- **If you need to convert a Markdown doc to PDF**: go to `mdconvert-cli/` — use `mdconvert input.md output.pdf`, not paperwork.
- **If you need to transcribe audio**: go to `transcribe-cli/` — requires Google Cloud credentials.
- **If you need to generate images or video**: go to `imagen-cli/` (images) or `genvid-cli/` (video) — both require API keys in environment.
- **If you need to scrape a page that requires JavaScript**: go to `web-scraper-cli/` — use when curl/wget return empty or partial content.
- **Do not read `dbt-cli/` source** unless troubleshooting a dbt adapter issue — it is a dependency environment, not a custom tool.
- **Do not enter `zotero-cli/`** for production use — it is in design phase; check `_Design/01_PRD/prd.md` for planned capabilities.
- **All Python tools use `uv`** — never `pip install` or bare `python`. Run from the tool's directory with `uv run <command>` or install globally with `uv tool install .`.

---

Last Updated: 2026-05-13
