# Code Visualization - Tools Landscape

---
tags: [python, visualization, static-analysis, dependencies, architecture]
created: 2026-03-06
author: Orlando Bruno
---

## Overview

Comparison of tools for understanding code relationships visually. Organized by what they reveal and how they work.

## Auto-Generated Diagrams (Static Analysis)

### pydeps - Package Dependency Graphs

- **What**: Analyzes Python package imports, generates dependency graph
- **Output**: SVG/PNG via Graphviz (DOT format)
- **Install**: `uv add --dev pydeps` + Graphviz (`brew install graphviz`)
- **Usage**: `uv run pydeps my_package --max-bacon=2 --cluster`
- **Strengths**: Shows real import relationships, catches circular dependencies, configurable depth
- **Limitations**: DOT output only (no native Mermaid), can be noisy on large codebases
- **Best for**: Package-level dependency overview, detecting coupling anti-patterns
- **Docs**: https://github.com/thebjorn/pydeps

### pyan3 - Call Graph Generator

- **What**: Static analysis of function calls across Python files
- **Output**: DOT/SVG
- **Install**: `uv add --dev pyan3`
- **Usage**: `uv run pyan3 src/**/*.py --dot --grouped > call_graph.dot`
- **Strengths**: Shows who calls whom across modules, reveals hidden coupling
- **Limitations**: Static analysis only (misses dynamic dispatch), DOT output
- **Best for**: Understanding execution flow between pipeline stages
- **Docs**: https://github.com/Technologicat/pyan

### pyreverse - UML Class Diagrams

- **What**: Part of pylint, generates UML class and package diagrams
- **Output**: DOT/PNG/SVG/PlantUML/Mermaid (Mermaid support added in pylint 3.x)
- **Install**: Comes with pylint (`uv add --dev pylint`)
- **Usage**: `uv run pyreverse -o mmd -p MyProject src/packages/`
- **Strengths**: Native Mermaid output (`-o mmd`), class hierarchies, package diagrams
- **Limitations**: Focused on classes/types, less useful for procedural/functional code
- **Best for**: Understanding class relationships and type hierarchies
- **Docs**: https://pylint.readthedocs.io/en/latest/pyreverse.html

### import-linter - Dependency Rule Enforcement

- **What**: Define architectural rules, lint against them
- **Output**: Text reports (pass/fail)
- **Install**: `uv add --dev import-linter`
- **Usage**: Define contracts in `pyproject.toml`, run `uv run lint-imports`
- **Strengths**: Enforces architectural boundaries (e.g., "delivery must not import ingestion")
- **Limitations**: Not visual (text reports), requires manual rule definition
- **Best for**: CI/CD enforcement of module boundaries
- **Docs**: https://github.com/seddonym/import-linter

### code2flow - Function Flowcharts

- **What**: Converts individual Python functions to flowcharts
- **Output**: DOT, SVG, **Mermaid** (native support)
- **Install**: `uv add --dev code2flow`
- **Usage**: `uv run code2flow my_function -o mermaid`
- **Strengths**: Native Mermaid, good for understanding complex function logic
- **Limitations**: Single-function scope, doesn't show inter-module relationships
- **Best for**: Documenting complex algorithm logic within a function
- **Docs**: https://github.com/scottrogowski/code2flow

## Interactive Exploration

### VS Code Call Hierarchy (Built-in)

- **What**: Right-click any function/method -> "Show Call Hierarchy"
- **Incoming**: Who calls this function?
- **Outgoing**: What does this function call?
- **Strengths**: Zero setup, works immediately, navigable
- **Limitations**: Not exportable, one function at a time

### Sourcetrail (Archived)

- **What**: Interactive source code explorer with visual graph
- **Status**: Archived (no longer maintained) but still functional
- **Install**: Download from GitHub releases
- **Strengths**: Beautiful interactive graphs, click-to-navigate
- **Limitations**: Discontinued, may not support newest Python features
- **Docs**: https://github.com/CoatiSoftware/Sourcetrail

## DOT to Mermaid Conversion

For tools that output DOT but not Mermaid:

### graphviz2mermaid (npm)

```bash
npm install -g graphviz2mermaid
pydeps my_package --no-show --no-output | graphviz2mermaid
```

### Manual / AI Conversion

Feed DOT output to Claude/LLM and ask for Mermaid translation. Works well for small-to-medium graphs.

## Custom Script: py_to_mermaid.py

See `tools/py_to_mermaid.py` - a lightweight custom script that:
1. Walks a Python package directory
2. Parses imports via `ast` module
3. Outputs Mermaid `flowchart` directly (no Graphviz dependency)

Documentation: `Code-Visualization--Mermaid-Generator.md`

## Recommended Workflow

```mermaid
flowchart TD
    A[Start: Want to understand codebase] --> B{What level?}
    B -->|Package dependencies| C[pydeps or py_to_mermaid.py]
    B -->|Function calls| D[pyan3 or VS Code Call Hierarchy]
    B -->|Class structure| E["pyreverse (-o mmd for Mermaid)"]
    B -->|Single function logic| F[code2flow --mermaid]
    C --> G[Review diagram for anti-patterns]
    D --> G
    E --> G
    F --> G
    G --> H{Anti-patterns found?}
    H -->|Circular deps| I[import-linter to enforce rules]
    H -->|Clean| J[Document in README with Mermaid]
```

## Decision Matrix

| Need | Tool | Mermaid? | Setup |
|------|------|----------|-------|
| Package imports overview | **py_to_mermaid.py** | Native | Zero (custom script) |
| Package imports (detailed) | **pydeps** | Via converter | `brew install graphviz` |
| Call graphs | **pyan3** | Via converter | `uv add --dev pyan3` |
| Class diagrams | **pyreverse** | Native (`-o mmd`) | `uv add --dev pylint` |
| Function flowcharts | **code2flow** | Native | `uv add --dev code2flow` |
| Boundary enforcement | **import-linter** | N/A (text) | `uv add --dev import-linter` |
| Daily exploration | **VS Code Call Hierarchy** | N/A | Built-in |

---
Last Updated: 2026-03-06
