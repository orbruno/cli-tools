# CLI-Tools

Centralized location for reusable command-line tools and utilities used across projects.

## Overview

This directory contains custom CLI tools, scripts, and utilities that enhance the development workflow across different projects and domains.

## Contents

### imagen-cli/
**AI Image Generation & Editing CLI Tool**

Generate and edit images using Google's Imagen 3 models via the Gemini API.

- **Command**: `genimg`
- **Features**:
  - Text-to-image generation
  - Image editing with reference images
  - Multiple edit modes (reference, inpaint, outpaint)
  - Multiple Imagen models (fast/generate)
  - Smart context-aware save locations
  - Works seamlessly with Turri.cr project structure
  - Multiple aspect ratios (1:1, 16:9, 9:16, 4:3, 3:4)

**Quick Start:**
```bash
cd ~/Documents/Dev/CLI-Tools/imagen-cli
./install.sh
genimg "a beautiful sunset" --ask
genimg "make it more vibrant" -r photo.jpg
```

**Documentation:**
- `imagen-cli/QUICK-START.md` - Quick reference
- `imagen-cli/IMAGE-EDITING-GUIDE.md` - Complete image editing guide
- `imagen-cli/README.md` - Full documentation
- `imagen-cli/INSTALL.md` - Installation guide

---

### web-scraper-cli/
**Puppeteer Web Scraper for JavaScript-Heavy Pages**

Scrape and download files from SPAs where standard tools fail. Uses Puppeteer (headless Chrome) to render JavaScript and capture authenticated download URLs.

- **Command**: `webscrape`
- **Features**:
  - Renders JavaScript before extracting content
  - Captures AWS S3 signed URLs from network requests
  - Extracts proper filenames from URL-encoded parameters
  - Downloads PDFs, images, audio, and other files
  - Takes full-page screenshots
  - Outputs structured JSON results

**Quick Start:**
```bash
cd ~/Documents/Dev/CLI-Tools/web-scraper-cli
uv sync
uv run webscrape scrape "https://taskcards.de/board/..." --download
```

**Commands:**
- `webscrape scrape <URL>` - List downloadable files
- `webscrape scrape <URL> --download` - Download files
- `webscrape info` - Check installation status
- `webscrape install` - Install Puppeteer dependencies

**Documentation:** `web-scraper-cli/README.md`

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

1. Create a new subdirectory: `~/Documents/Dev/CLI-Tools/[tool-name]/`
2. Include comprehensive documentation:
   - `README.md` - Overview and usage
   - `INSTALL.md` - Installation instructions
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

## Docker Image

All CLI tools are available in a single Docker image for easy deployment and consistent environments.

### Configuration-Based Build

The Docker image is built from `cli-tools.yml` configuration. You can enable/disable tools as needed:

```yaml
# cli-tools.yml
tools:
  web-scraper-cli:
    enabled: true    # Include this tool
    repo: "https://github.com/orbruno/web-scraper-cli.git"
    command: webscrape
    ...

  imagen-cli:
    enabled: false   # Exclude this tool
    ...
```

### Building

```bash
# Install PyYAML (required for build script)
pip install pyyaml

# Build with default config (all tools)
python build.py

# List available tools
python build.py --list

# Generate Dockerfile without building (dry run)
python build.py --dry-run

# Use custom config
python build.py --config my-config.yml
```

### Quick Start

```bash
# Build the image (uses cli-tools.yml)
python build.py

# Or build directly with static Dockerfile
docker build -t cli-tools .

# Run interactively
docker run -it cli-tools bash

# Run a specific command
docker run -it -v $(pwd):/workspace cli-tools webscrape scrape "https://example.com"

# With docker-compose (includes volume mounts)
docker-compose run cli-tools bash
```

### Available Commands in Docker

| Command | Description |
|---------|-------------|
| `webscrape` | Scrape files from JavaScript-heavy pages |
| `mdconvert` | Convert Markdown to PDF or DOCX |
| `md2pdf` | Alias for mdconvert |
| `genimg` | Generate images with Google Imagen API |
| `qrgen` | Generate branded QR codes |
| `update-cli-tools` | Pull latest from GitHub and reinstall |

### Environment Variables

For `genimg` (imagen-cli), set your Google AI API key:

```bash
# Via docker run
docker run -it -e GOOGLE_AI_API_KEY=your-key cli-tools genimg "a sunset"

# Via docker-compose (uses .env file)
echo "GOOGLE_AI_API_KEY=your-key" > .env
docker-compose run cli-tools genimg "a sunset"
```

### Updating Tools

The tools are cloned from GitHub, so you can update them without rebuilding.

#### Manual Update

```bash
docker run -it cli-tools update-cli-tools
```

#### Auto-Update on Container Start

Use environment variables to automatically check/update when the container starts:

```bash
# Check for updates (notify only, don't install)
docker run -it -e CLI_TOOLS_UPDATE_CHECK=true cli-tools bash

# Automatically pull and install updates
docker run -it -e CLI_TOOLS_AUTO_UPDATE=true cli-tools bash
```

#### With docker-compose

```bash
# Enable auto-update in .env
echo "CLI_TOOLS_AUTO_UPDATE=true" >> .env

# Or just check for updates
echo "CLI_TOOLS_UPDATE_CHECK=true" >> .env

# Run - updates will be checked/applied on start
docker-compose run cli-tools bash
```

With persistent volumes (docker-compose), updates persist between container restarts.

---

## Future Tools (Ideas)

Potential tools to add:
- Product data extraction CLI
- Batch image processor for products
- Content generator for social media
- Invoice/receipt parser

---

**Location**: `~/Documents/Dev/CLI-Tools/`
**Created**: 2025-11-26
**Last Updated**: 2026-02-03
