#!/usr/bin/env python3
"""
py_to_mermaid.py - Generate Mermaid diagrams from Python package imports.

Walks a Python project directory, parses import statements via the `ast` module,
and outputs a Mermaid flowchart showing how modules and packages depend on each other.

Usage:
    # Package-level view (default) — shows how top-level packages connect
    python py_to_mermaid.py /path/to/src/packages/

    # Module-level view — shows individual .py file relationships
    python py_to_mermaid.py /path/to/src/packages/ --level module

    # Filter to only show internal dependencies (skip stdlib + third-party)
    python py_to_mermaid.py /path/to/src/packages/ --internal-only

    # Output to file
    python py_to_mermaid.py /path/to/src/packages/ -o architecture.mmd

    # Custom root packages (auto-detected by default)
    python py_to_mermaid.py /path/to/src/ --packages ingestion normalization ai_processing delivery
"""

from __future__ import annotations

import argparse
import ast
import sys
from collections import defaultdict
from pathlib import Path


def find_python_files(root: Path, exclude_patterns: tuple[str, ...] = ()) -> list[Path]:
    """Find all .py files under root, excluding specified patterns."""
    default_excludes = (".venv", "__pycache__", ".git", "node_modules", "baml_client")
    all_excludes = default_excludes + exclude_patterns

    files = []
    for py_file in root.rglob("*.py"):
        if any(part in py_file.parts for part in all_excludes):
            continue
        files.append(py_file)
    return files


def detect_packages(root: Path) -> list[str]:
    """Auto-detect top-level package names from directory structure.

    Handles both flat layouts and src-layout packages:
      packages/ingestion/src/ingestion/  -> 'ingestion'
      packages/ingestion/               -> 'ingestion'
      src/my_package/                    -> 'my_package'
    """
    packages = set()

    # Check for workspace-style: packages/*/src/*/
    packages_dir = root / "packages"
    if packages_dir.is_dir():
        for pkg_dir in packages_dir.iterdir():
            if not pkg_dir.is_dir() or pkg_dir.name.startswith((".", "_")):
                continue
            # Look for src-layout
            src_dir = pkg_dir / "src"
            if src_dir.is_dir():
                for inner in src_dir.iterdir():
                    if inner.is_dir() and (inner / "__init__.py").exists():
                        packages.add(inner.name)
            elif (pkg_dir / "__init__.py").exists():
                packages.add(pkg_dir.name)

    # Check for flat layout: direct subdirs with __init__.py
    if not packages:
        for item in root.iterdir():
            if item.is_dir() and (item / "__init__.py").exists():
                packages.add(item.name)

    # Check for src-layout: src/*/
    if not packages:
        src_dir = root / "src"
        if src_dir.is_dir():
            for item in src_dir.iterdir():
                if item.is_dir() and (item / "__init__.py").exists():
                    packages.add(item.name)

    return sorted(packages)


def extract_imports(filepath: Path) -> list[str]:
    """Extract all import module names from a Python file."""
    try:
        source = filepath.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(filepath))
    except (SyntaxError, UnicodeDecodeError):
        return []

    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append(node.module)
    return imports


def resolve_module_name(filepath: Path, root: Path) -> str:
    """Derive a dotted module name from a file path relative to root.

    Handles src-layout by stripping 'packages/X/src/' prefix.
    """
    rel = filepath.relative_to(root)
    parts = list(rel.parts)

    # Strip packages/X/src/ prefix if present
    if len(parts) >= 3 and parts[0] == "packages" and parts[2] == "src":
        parts = parts[3:]
    elif len(parts) >= 2 and parts[0] == "src":
        parts = parts[1:]

    # Remove .py extension from last part
    if parts and parts[-1].endswith(".py"):
        parts[-1] = parts[-1][:-3]

    # Remove __init__ (it represents the package itself)
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]

    return ".".join(parts)


def build_dependency_graph(
    root: Path,
    internal_packages: list[str],
    level: str = "package",
    internal_only: bool = True,
    exclude_patterns: tuple[str, ...] = (),
) -> dict[str, set[str]]:
    """Build a dependency graph from Python source files.

    Args:
        root: Root directory to scan
        internal_packages: List of known internal package names
        level: 'package' for top-level package view, 'module' for file-level view
        internal_only: If True, only show edges between internal packages
        exclude_patterns: Additional directory names to exclude

    Returns:
        Dict mapping source -> set of targets
    """
    graph: dict[str, set[str]] = defaultdict(set)
    py_files = find_python_files(root, exclude_patterns)

    for filepath in py_files:
        source_module = resolve_module_name(filepath, root)
        if not source_module:
            continue

        source_pkg = source_module.split(".")[0]
        if source_pkg not in internal_packages:
            continue

        source_key = source_pkg if level == "package" else source_module

        for imp in extract_imports(filepath):
            imp_pkg = imp.split(".")[0]

            if internal_only and imp_pkg not in internal_packages:
                continue

            target_key = imp_pkg if level == "package" else imp

            # Skip self-references at the chosen level
            if target_key == source_key:
                continue

            graph[source_key].add(target_key)

    return dict(graph)


def graph_to_mermaid(
    graph: dict[str, set[str]],
    title: str = "Module Dependencies",
    direction: str = "LR",
) -> str:
    """Convert a dependency graph to Mermaid flowchart syntax.

    Args:
        graph: Dict mapping source -> set of targets
        title: Diagram title (added as comment)
        direction: Mermaid direction (LR, TD, BT, RL)

    Returns:
        Mermaid flowchart string
    """
    lines = [
        f"%% {title}",
        f"%% Auto-generated by py_to_mermaid.py",
        f"flowchart {direction}",
    ]

    # Collect all nodes
    all_nodes: set[str] = set()
    for source, targets in graph.items():
        all_nodes.add(source)
        all_nodes.update(targets)

    # Create node definitions with sanitized IDs
    node_ids: dict[str, str] = {}
    for node in sorted(all_nodes):
        safe_id = node.replace(".", "_").replace("-", "_")
        node_ids[node] = safe_id
        display_name = node.split(".")[-1] if "." in node else node
        lines.append(f"    {safe_id}[{display_name}]")

    lines.append("")

    # Create edges
    edges_seen: set[tuple[str, str]] = set()
    for source in sorted(graph):
        for target in sorted(graph[source]):
            edge = (node_ids[source], node_ids[target])
            if edge not in edges_seen:
                edges_seen.add(edge)
                lines.append(f"    {edge[0]} --> {edge[1]}")

    # Style nodes that have no outgoing edges (leaf nodes)
    leaf_nodes = all_nodes - set(graph.keys())
    if leaf_nodes:
        lines.append("")
        leaf_ids = " & ".join(node_ids[n] for n in sorted(leaf_nodes))
        lines.append(f"    style {leaf_ids} fill:#e1f5fe")

    # Style nodes that have no incoming edges (root nodes)
    all_targets: set[str] = set()
    for targets in graph.values():
        all_targets.update(targets)
    root_nodes = set(graph.keys()) - all_targets
    if root_nodes:
        root_ids = " & ".join(node_ids[n] for n in sorted(root_nodes))
        lines.append(f"    style {root_ids} fill:#c8e6c9")

    return "\n".join(lines)


def print_summary(graph: dict[str, set[str]], internal_packages: list[str]) -> None:
    """Print a text summary of the dependency analysis."""
    all_targets: set[str] = set()
    for targets in graph.values():
        all_targets.update(targets)

    print("\n--- Dependency Summary ---", file=sys.stderr)
    print(f"Packages analyzed: {', '.join(internal_packages)}", file=sys.stderr)
    print(f"Total edges: {sum(len(t) for t in graph.values())}", file=sys.stderr)

    # Detect potential issues
    issues = []

    # Circular dependencies (at package level)
    for source, targets in graph.items():
        for target in targets:
            if target in graph and source in graph[target]:
                issues.append(f"  Circular: {source} <-> {target}")

    # Packages with many dependencies (potential god modules)
    for source, targets in graph.items():
        if len(targets) > len(internal_packages) * 0.6:
            issues.append(f"  High coupling: {source} depends on {len(targets)} packages")

    # Isolated packages (no connections)
    connected = set(graph.keys()) | all_targets
    isolated = set(internal_packages) - connected
    for pkg in isolated:
        issues.append(f"  Isolated: {pkg} has no connections")

    if issues:
        print("\nPotential issues:", file=sys.stderr)
        for issue in issues:
            print(issue, file=sys.stderr)
    else:
        print("\nNo obvious anti-patterns detected.", file=sys.stderr)
    print("", file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate Mermaid dependency diagrams from Python source code.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "root",
        type=Path,
        help="Root directory to scan for Python files",
    )
    parser.add_argument(
        "--level",
        choices=["package", "module"],
        default="package",
        help="Granularity level: 'package' (top-level) or 'module' (file-level). Default: package",
    )
    parser.add_argument(
        "--packages",
        nargs="+",
        help="Internal package names (auto-detected if omitted)",
    )
    parser.add_argument(
        "--internal-only",
        action="store_true",
        default=True,
        help="Only show internal dependencies (default: True)",
    )
    parser.add_argument(
        "--include-external",
        action="store_true",
        help="Also show external/third-party dependencies",
    )
    parser.add_argument(
        "--direction",
        choices=["LR", "TD", "BT", "RL"],
        default="LR",
        help="Mermaid flowchart direction. Default: LR (left to right)",
    )
    parser.add_argument(
        "--title",
        default="Module Dependencies",
        help="Diagram title (added as comment)",
    )
    parser.add_argument(
        "-o", "--output",
        type=Path,
        help="Output file (default: stdout)",
    )
    parser.add_argument(
        "--exclude",
        nargs="*",
        default=[],
        help="Additional directory names to exclude from scanning",
    )
    parser.add_argument(
        "--no-summary",
        action="store_true",
        help="Skip the text summary of anti-patterns",
    )

    args = parser.parse_args()

    root = args.root.resolve()
    if not root.is_dir():
        print(f"Error: {root} is not a directory", file=sys.stderr)
        sys.exit(1)

    # Detect or use provided packages
    internal_packages = args.packages or detect_packages(root)
    if not internal_packages:
        print(f"Error: No Python packages found under {root}", file=sys.stderr)
        print("Use --packages to specify them manually", file=sys.stderr)
        sys.exit(1)

    print(f"Detected packages: {', '.join(internal_packages)}", file=sys.stderr)

    internal_only = not args.include_external

    graph = build_dependency_graph(
        root=root,
        internal_packages=internal_packages,
        level=args.level,
        internal_only=internal_only,
        exclude_patterns=tuple(args.exclude),
    )

    if not graph:
        print("No dependencies found between the specified packages.", file=sys.stderr)
        print("This might mean the packages don't import each other.", file=sys.stderr)
        sys.exit(0)

    mermaid = graph_to_mermaid(
        graph=graph,
        title=args.title,
        direction=args.direction,
    )

    if args.output:
        args.output.write_text(mermaid, encoding="utf-8")
        print(f"Mermaid diagram written to {args.output}", file=sys.stderr)
    else:
        print(mermaid)

    if not args.no_summary:
        print_summary(graph, internal_packages)


if __name__ == "__main__":
    main()
