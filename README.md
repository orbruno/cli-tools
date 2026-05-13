# CLI-Tools

Centralized location for reusable command-line tools and utilities used across projects.

## Overview

This directory contains custom CLI tools, scripts, and utilities that enhance the development workflow across different projects and domains.

## Contents

| Tool | Command | Description |
|------|---------|-------------|
| `web-scraper-cli/` | `webscrape` | Scrape files from JavaScript-heavy pages |
| `mdconvert-cli/` | `mdconvert`, `md2pdf` | Convert Markdown to PDF or DOCX |
| `imagen-cli/` | `genimg` | Generate images with Google Imagen API |
| `qr-gen-cli/` | `qrgen` | Generate branded QR codes |
| `duplicate-finder-cli/` | `dupfind` | Find duplicate files |
| `definition-extractor-cli/` | `defextract` | Extract structured definitions from PDFs |
| `transcribe-cli/` | `transcribe` | Transcribe audio with Google Cloud Speech-to-Text (Chirp) |
| `genvid-cli/` | `genvid` | Generate videos with Kling 3.0 (fal.ai) and Veo 3.1 |

---

### web-scraper-cli/
**Puppeteer Web Scraper for JavaScript-Heavy Pages**

Scrape and download files from SPAs where standard tools fail. Uses Puppeteer (headless Chrome) to render JavaScript and capture authenticated download URLs.

- **Command**: `webscrape`
- **Repo**: [github.com/orbruno/web-scraper-cli](https://github.com/orbruno/web-scraper-cli)
- **Features**:
  - Renders JavaScript before extracting content
  - Captures AWS S3 signed URLs from network requests
  - Extracts proper filenames from URL-encoded parameters
  - Downloads PDFs, images, audio, and other files
  - Takes full-page screenshots
  - Outputs structured JSON results

**Quick Start:**
```bash
cd web-scraper-cli
uv sync
uv run webscrape scrape "https://example.com" --download
```

---

### mdconvert-cli/
**Markdown to PDF/DOCX Converter**

Convert Markdown files to beautifully formatted PDFs or DOCX documents.

- **Command**: `mdconvert`, `md2pdf`
- **Repo**: [github.com/orbruno/mdconvert-cli](https://github.com/orbruno/mdconvert-cli)
- **Features**:
  - Markdown to PDF conversion (WeasyPrint)
  - Markdown to DOCX conversion (Pandoc)
  - Custom styling support

**Quick Start:**
```bash
cd mdconvert-cli
uv sync
uv run mdconvert document.md output.pdf
```

---

### imagen-cli/
**AI Image Generation & Editing CLI Tool**

Generate and edit images using Google's Imagen 3 models via the Gemini API.

- **Command**: `genimg`
- **Repo**: [github.com/orbruno/image-cli](https://github.com/orbruno/image-cli)
- **Features**:
  - Text-to-image generation
  - Image editing with reference images
  - Multiple edit modes (reference, inpaint, outpaint)
  - Multiple Imagen models (fast/generate)
  - Multiple aspect ratios (1:1, 16:9, 9:16, 4:3, 3:4)

**Quick Start:**
```bash
cd imagen-cli
uv sync
export GOOGLE_AI_API_KEY=your-key
uv run genimg "a beautiful sunset" --ask
```

**Documentation:**
- `imagen-cli/QUICK-START.md` - Quick reference
- `imagen-cli/IMAGE-EDITING-GUIDE.md` - Complete image editing guide

---

### qr-gen-cli/
**Branded QR Code Generator**

Generate QR codes with custom branding and styling.

- **Command**: `qrgen`
- **Repo**: [github.com/orbruno/qr-gen-cli](https://github.com/orbruno/qr-gen-cli)

**Quick Start:**
```bash
cd qr-gen-cli
uv sync
uv run qrgen "https://example.com" -o qr.png
```

---

### duplicate-finder-cli/
**Duplicate File Finder**

Find and manage duplicate files in directories.

- **Command**: `dupfind`

**Quick Start:**
```bash
cd duplicate-finder-cli
uv sync
uv run dupfind /path/to/search
```

---

## Installation Philosophy

Tools in this directory follow these principles:

1. **UV-based** - Use UV package manager for Python tools
2. **Editable installs** - `-e .` for development
3. **Global access** - Install CLI commands globally
4. **Project-aware** - Detect context and adapt behavior
5. **Environment-based config** - Use `.env` files for sensitive data

## Adding New Tools

When creating new development tools:

1. Create a new subdirectory: `[tool-name]/`
2. Include comprehensive documentation:
   - `README.md` - Overview and usage
   - `INSTALL.md` - Installation instructions (optional)
   - `QUICK-START.md` - Quick reference (optional)
3. Follow naming conventions (kebab-case for directories)
4. Use UV for Python projects
5. Update this README with the new tool

## Environment Setup

Tools may require environment variables. Standard practice:

1. Create `.env.example` in tool directory
2. Document required variables
3. User creates `.env` from example
4. Never commit `.env` files (use `.gitignore`)

## Docker Usage

For Docker-based usage, see `Dockerfiles/cli-tools-base/` which provides a base image with all dependencies. Tools are cloned dynamically at container startup.

---

### definition-extractor-cli/
**Domain-Agnostic Definition Extraction from PDFs**

Extract structured definitions and examples from PDF documents using semantic matching (sentence-transformers) and LLM-based extraction (BAML + Gemini). All domain knowledge comes from a user-provided YAML config.

- **Command**: `defextract`
- **Features**:
  - YAML-driven concept configuration (domain-agnostic)
  - PDF processing via Docling with caching
  - Semantic section matching via sentence-transformers
  - LLM extraction via BAML + Gemini with confidence scoring
  - Dry-run mode (no LLM calls)
  - Rich terminal output with progress bars and summary tables

**Quick Start:**
```bash
cd definition-extractor-cli
uv sync
defextract init > config.yaml
defextract validate config.yaml
export GOOGLE_API_KEY=your-key
defextract extract ./pdfs -c config.yaml --dry-run
```

---

### transcribe-cli/
**Audio Transcription with Google Cloud Speech-to-Text v2 (Chirp)**

Transcribe audio files in multiple languages using Google Cloud Speech-to-Text v2 with Chirp models. Supports local files and GCS URIs, with text, SRT, and JSON output formats.

- **Command**: `transcribe`
- **Features**:
  - Chirp 2 and Chirp 3 speech models
  - Automatic language detection or explicit language codes (up to 3)
  - Text, SRT subtitle, and JSON output formats
  - Word-level timestamps
  - Local files (sync) and GCS URIs (batch)

**Quick Start:**
```bash
cd transcribe-cli
uv sync
gcloud services enable speech.googleapis.com --project=YOUR_PROJECT
uv run transcribe recording.mp3 -l en-US
uv run transcribe interview.wav -l es-ES -f srt -o subs.srt
```

---

### genvid-cli/
**AI Video Generation CLI Tool**

Generate videos using Kling 3.0 (via fal.ai) and Google Veo 3.1. Supports text-to-video, image-to-video, multi-shot storyboarding, reference images, batch generation, and 4K output.

- **Command**: `genvid`
- **Features**:
  - 3 providers: Kling Standard, Kling Pro, Veo 3.1
  - Text-to-video and image-to-video (start + end frames)
  - Multi-shot storyboarding (Kling, up to 6 pipe-separated shots)
  - Reference images for style guidance (Veo, up to 3)
  - Audio generation, CFG scale, negative prompts
  - Resolution control including 4K (Veo)
  - Batch generation of 1-4 videos (Veo)
  - Metadata markdown files alongside each video

**Quick Start:**
```bash
cd genvid-cli
uv sync
export FAL_KEY=your-fal-key
uv run genvid "a sunset timelapse" --ask
```

**Documentation:**
- `genvid-cli/QUICK-START.md` - Quick reference
- `genvid-cli/FEATURES.md` - Full feature reference

---

## Future Tools (Ideas)

Potential tools to add:
- Product data extraction CLI
- Batch image processor for products
- Content generator for social media
- Invoice/receipt parser

---

**Location**: `~/Documents/Areas/Software-Dev/CLI-Tools/`
**Last Updated**: 2026-02-17
