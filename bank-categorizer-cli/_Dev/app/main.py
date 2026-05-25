"""Bank Categorizer CLI - Main entry point."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from app.core.config import CategoryConfig, resolve_config_path
from app.errors import ExitCode
from app.output import is_tty, print_error, print_json, stderr_console
from app.services.categorizer import BankCategorizer, CategorizedTransaction

app = typer.Typer(
    name="bank-cat",
    help="Categorize bank statements using LLM.",
    add_completion=False,
    no_args_is_help=True,
)

config_app = typer.Typer(
    name="config",
    help="Manage configuration.",
    no_args_is_help=True,
)
app.add_typer(config_app, name="config")

adapter_app = typer.Typer(
    name="adapter",
    help="Manage bank adapters.",
    no_args_is_help=True,
)
app.add_typer(adapter_app, name="adapter")

_stdout_console = Console()


# ---------------------------------------------------------------------------
# process
# ---------------------------------------------------------------------------

@app.command(
    epilog=(
        "Example:\n\n"
        "  bank-cat process statement.csv\n"
        "  bank-cat process statement.csv -o out.csv\n"
        "  bank-cat process statement.csv --dry-run"
    )
)
def process(
    input_file: Path = typer.Argument(
        ...,
        help="Path to bank statement CSV file",
        exists=True,
        readable=True,
    ),
    output: Optional[Path] = typer.Option(
        None,
        "--output",
        "-o",
        help="Output CSV file path (default: <input>_categorized.csv)",
    ),
    config: Optional[Path] = typer.Option(
        None,
        "--config",
        "-c",
        help="Path to categories YAML config file",
    ),
    adapter: Optional[Path] = typer.Option(
        None,
        "--adapter",
        "-a",
        help="Path to bank adapter YAML file (default: auto-detect from file content)",
    ),
    dry_run: bool = typer.Option(
        False,
        "--dry-run",
        help="Preview the operation without calling LLM or writing files",
    ),
) -> None:
    """Process and categorize a bank statement."""
    if output is None:
        output = input_file.with_name(input_file.stem + "_categorized" + input_file.suffix)

    try:
        config_path = resolve_config_path(input_file, config)
    except FileNotFoundError as e:
        print_error(
            what="config file not found",
            reason=str(e),
            suggestion="Place a categories.yaml next to your input file or pass --config",
            help_cmd="bank-cat process --help",
        )
        raise typer.Exit(ExitCode.DOMAIN_ERROR)

    if dry_run:
        _process_dry_run(input_file, output, config_path, adapter)
        return

    _process_live(input_file, output, config, config_path, adapter)


def _process_dry_run(
    input_file: Path,
    output: Path,
    config_path: Path,
    adapter_path: Optional[Path] = None,
) -> None:
    """Parse only — no LLM, no file write."""
    from app.adapters import resolve_adapter, AdapterParser

    try:
        resolved_adapter, adapter_source = resolve_adapter(input_file, adapter_path)
        raw = AdapterParser(resolved_adapter).parse_file(input_file)
    except Exception as e:
        print_error(
            what="failed to parse bank statement",
            reason=str(e),
            suggestion="Verify the file is a valid CSV export and a matching adapter exists",
            help_cmd="bank-cat process --help",
        )
        raise typer.Exit(ExitCode.DOMAIN_ERROR)

    print_json(
        {
            "dry_run": True,
            "operation": "process",
            "input_file": str(input_file.resolve()),
            "output_file": str(output.resolve()),
            "config_file": str(config_path),
            "adapter": {
                "id": resolved_adapter.id,
                "name": resolved_adapter.name,
                "source": adapter_source,
            },
            "transactions_found": len(raw),
        }
    )


def _process_live(
    input_file: Path,
    output: Path,
    config: Optional[Path],
    config_path: Path,
    adapter_path: Optional[Path] = None,
) -> None:
    """Full run: parse → LLM categorize → write CSV."""
    tty = is_tty()

    if tty:
        _stdout_console.print(f"[dim]Using config: {config_path}[/dim]")

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=stderr_console,
            transient=True,
        ) as progress:
            progress.add_task("Parsing bank statement...", total=None)
            categorizer = BankCategorizer(input_file, config, adapter_path)
            progress.add_task("Categorizing transactions with LLM...", total=None)
            try:
                transactions = categorizer.process()
            except ImportError as e:
                print_error(
                    what="BAML client not generated",
                    reason=str(e),
                    suggestion="Run: cd app/models/baml_src && baml-cli generate",
                    help_cmd="bank-cat process --help",
                )
                raise typer.Exit(ExitCode.DOMAIN_ERROR)
    except typer.Exit:
        raise
    except Exception as e:
        print_error(
            what="failed to process bank statement",
            reason=str(e),
            suggestion="Check the input file format and your API key in .env",
            help_cmd="bank-cat process --help",
        )
        raise typer.Exit(ExitCode.FAILURE)

    categorizer.to_csv(transactions, output)

    if tty:
        _print_rich_summary(transactions, output)
    else:
        rows = [
            {
                "fecha": tx.fecha,
                "descripcion_original": tx.descripcion_original,
                "descripcion_limpia": tx.descripcion_limpia,
                "beneficiario": tx.beneficiario,
                "categoria": tx.categoria,
                "proyecto": tx.proyecto,
                "monto": tx.monto,
                "tipo": tx.tipo,
            }
            for tx in transactions
        ]
        print_json(
            {
                "data": rows,
                "meta": {
                    "total": len(transactions),
                    "output_file": str(output.resolve()),
                },
            }
        )


def _print_rich_summary(transactions: list[CategorizedTransaction], output: Path) -> None:
    """Human-friendly summary table — TTY only."""
    _stdout_console.print(f"\n[green]Processed {len(transactions)} transactions[/green]")

    if not transactions:
        return

    by_category: dict[str, list] = defaultdict(list)
    for tx in transactions:
        by_category[tx.categoria].append(tx)

    table = Table(title="Category Summary")
    table.add_column("Category", style="cyan")
    table.add_column("Count", justify="right")
    table.add_column("Total", justify="right", style="green")

    for cat, txs in sorted(by_category.items()):
        total = sum(tx.monto for tx in txs)
        table.add_row(cat, str(len(txs)), f"${total:,.2f}")

    _stdout_console.print(table)
    _stdout_console.print(f"\n[green]Saved to: {output}[/green]")


# ---------------------------------------------------------------------------
# config show
# ---------------------------------------------------------------------------

@config_app.command(
    "show",
    epilog=(
        "Example:\n\n"
        "  bank-cat config show statement.csv"
    ),
)
def config_show(
    input_file: Optional[Path] = typer.Argument(
        None,
        help="Bank statement path — used to resolve the categories config",
    ),
) -> None:
    """Show the resolved configuration for a given input file."""
    if input_file is None:
        print_error(
            what="missing argument: input_file",
            reason="input_file is required to resolve the categories config",
            suggestion="bank-cat config show statement.csv",
            help_cmd="bank-cat config show --help",
        )
        raise typer.Exit(ExitCode.ARGUMENT_MISUSE)

    try:
        config_path = resolve_config_path(input_file, None)
    except FileNotFoundError as e:
        print_error(
            what="config file not found",
            reason=str(e),
            suggestion="Place a categories.yaml next to your input file",
            help_cmd="bank-cat config show --help",
        )
        raise typer.Exit(ExitCode.DOMAIN_ERROR)

    cfg = CategoryConfig(config_path)

    if is_tty():
        _stdout_console.print(f"Config path: {config_path}")
        _stdout_console.print(f"\nCategories ({len(cfg.categories)}):")
        for cat in cfg.categories:
            _stdout_console.print(f"  - {cat['name']}")
    else:
        print_json(
            {
                "config_path": str(config_path),
                "categories": [c["name"] for c in cfg.categories],
                "default_category": cfg.default_category,
                "batch_size": cfg.batch_size,
            }
        )


# ---------------------------------------------------------------------------
# adapter
# ---------------------------------------------------------------------------

@adapter_app.command(
    "list",
    epilog=(
        "Example:\n\n"
        "  bank-cat adapter list\n"
        "  bank-cat adapter list --input statement.csv"
    ),
)
def adapter_list(
    input_file: Optional[Path] = typer.Option(
        None,
        "--input",
        "-i",
        help="Input CSV — includes any adjacent bank-adapter.yaml in results",
    ),
) -> None:
    """List all available bank adapters (built-in and user-defined)."""
    from app.adapters import list_adapters

    adapters = list_adapters(input_file)
    print_json({"adapters": adapters})


# ---------------------------------------------------------------------------
# version
# ---------------------------------------------------------------------------

@app.command(
    epilog="Example:\n\n  bank-cat version"
)
def version() -> None:
    """Show version information."""
    from app import __version__

    if is_tty():
        _stdout_console.print(f"bank-categorizer-cli v{__version__}")
    else:
        print_json({"version": __version__})


def main() -> None:
    """Main entry point."""
    app()


if __name__ == "__main__":
    main()
