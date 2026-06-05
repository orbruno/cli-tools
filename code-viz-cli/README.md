# code-viz-cli

CLI tool that analyzes Python codebases and generates Mermaid dependency diagrams.

## Status

**Design phase** — prototype script works, CLI wrapper not yet built.

## What Exists

```
code-viz-cli/
├── README.md               # This file
└── Design/
    ├── Code-Visualization--Tools-Landscape.md    # Tool comparison research
    ├── Code-Visualization--Mermaid-Generator.md  # Script documentation
    └── tools/
        └── py_to_mermaid.py                      # Working prototype script
```

## Prototype Usage

The script already works standalone:

```bash
# Package-level view
python3 Design/tools/py_to_mermaid.py /path/to/src/

# Module-level view
python3 Design/tools/py_to_mermaid.py /path/to/src/ --level module

# Output to file
python3 Design/tools/py_to_mermaid.py /path/to/src/ -o deps.mmd
```

## Next Steps (New Session)

- Design CLI interface (generate diagrams + render markdown report)
- Accept output directory parameter
- Package as installable tool (via `uv`)
- Add support for subgraph grouping in Mermaid output

## Related

- Reference: `~/Documents/Library/10-Reference/Professional/Programming/Code-Visualization/`
- Guide: `~/Documents/Library/20-Guides/Professional/Code-Visualization--Pattern-Analysis-Process.md`
- Applied to: EU-CERC project (dependency-diagrams.md in project root)

---
Last Updated: 2026-03-06
