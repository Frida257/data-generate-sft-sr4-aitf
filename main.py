"""CLI entry point for the Game Design Generator.

Usage:
    uv run main.py                                    # Run default schema, all pilot subjects
    uv run main.py --schema matching_pairs            # Specific schema
    uv run main.py --schema matching_pairs --schema label_diagram  # Multiple schemas
    uv run main.py --test                             # Test mode (1 entry per subject)
    uv run main.py --subject "Bahasa Indonesia"       # Filter by subject
    uv run main.py --kelas "Kelas 10"                 # Filter by kelas
    uv run main.py --jenjang SMA                      # Filter by jenjang
    uv run main.py --difficulty Low                   # Filter by difficulty level
    uv run main.py --variant 1                        # Filter by chunk variant folder
    uv run main.py --dry-run                          # Preview what would be generated
    uv run main.py --fail-fast-network                # Stop early if network is down
    uv run main.py --limit 100                        # Limit to exactly 100 generations
    uv run main.py --list-subjects                    # Show available subjects & data
    uv run main.py --list-schemas                     # Show available schema names
    uv run main.py --all-schema-pipeline              # Use system_prompt_all_schema.md as system,
                                                      # data-only [INPUT] as user prompt
    uv run main.py --all-schema-v2-pipeline           # Use system_prompt_all_schema_v2.md as system,
                                                      # difficulty-specific user prompt + [INPUT] block
"""

from __future__ import annotations

import argparse
import sys

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from src.config import DEFAULT_SCHEMA, SCHEMA_PROMPT_FILES

import sys
console = Console(file=open(sys.stdout.fileno(), mode='w', encoding='utf-8', closefd=False, buffering=1))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Game Design Generator — generates educational game designs via OpenRouter",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    # ── Schema selection ──
    parser.add_argument(
        "--schema",
        action="append",
        choices=list(SCHEMA_PROMPT_FILES.keys()),
        metavar="SCHEMA",
        help=(
            f"Schema(s) to use. Repeatable. "
            f"Available: {', '.join(SCHEMA_PROMPT_FILES.keys())}. "
            f"Default: {DEFAULT_SCHEMA}"
        ),
    )

    # ── Scope filters ──
    parser.add_argument(
        "--subject",
        action="append",
        help='Filter by mata_pelajaran. Repeatable. '
             'Example: --subject "Bahasa Indonesia"',
    )
    parser.add_argument(
        "--kelas",
        action="append",
        help='Filter by kelas. Repeatable. '
             'Example: --kelas "Kelas 10"',
    )
    parser.add_argument(
        "--jenjang",
        action="append",
        help='Filter by jenjang. Repeatable. '
             'Example: --jenjang SMA',
    )
    parser.add_argument(
        "--difficulty",
        action="append",
        choices=["Low", "Mid", "High"],
        help='Filter by difficulty level. Repeatable. '
             'Example: --difficulty Low --difficulty Mid',
    )
    parser.add_argument(
        "--variant",
        action="append",
        help='Filter by chunk variant folder number. Repeatable. '
             'Example: --variant 1 --variant 2',
    )

    # ── Mode flags ──
    parser.add_argument(
        "--test",
        action="store_true",
        default=False,
        help="Test mode: only process 1 entry per subject.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        default=False,
        help="Preview the generation plan without making API calls.",
    )
    parser.add_argument(
        "--auto-route",
        action="store_true",
        default=False,
        help="Dynamically route each subbab to its single classified natural schema.",
    )
    parser.add_argument(
        "--fail-fast-network",
        action="store_true",
        default=False,
        help="Stop early when network/DNS errors occur (after retries).",
    )
    parser.add_argument(
        "--all-schema-pipeline",
        action="store_true",
        default=False,
        help=(
            "Use the all-schema pipeline: system_prompt_all_schema.md as system prompt, "
            "data-only [INPUT] block as user prompt. "
            "Mutually exclusive with --schema and --auto-route."
        ),
    )
    parser.add_argument(
        "--all-schema-v2-pipeline",
        action="store_true",
        default=False,
        help=(
            "Use the all-schema v2 pipeline: system_prompt_all_schema_v2.md as system prompt, "
            "difficulty-specific user prompt (user_prompt_low/mid/high.md) + [INPUT] block as user prompt. "
            "Mutually exclusive with --schema, --auto-route, and --all-schema-pipeline."
        ),
    )
    parser.add_argument(
        "--list-subjects",
        action="store_true",
        default=False,
        help="List all available subjects from the data directory and exit.",
    )
    parser.add_argument(
        "--list-schemas",
        action="store_true",
        default=False,
        help="List all registered schema names and their files, then exit.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Limit the total number of generations to exactly N entries.",
    )

    return parser.parse_args()


def _build_filters(args: argparse.Namespace) -> dict | None:
    """Build a filters dict from CLI args."""
    filters: dict = {}
    if args.subject:
        filters["subject"] = args.subject
    if args.kelas:
        filters["kelas"] = args.kelas
    if args.jenjang:
        filters["jenjang"] = args.jenjang
    if args.difficulty:
        filters["difficulty"] = args.difficulty
    if args.variant:
        filters["variant"] = args.variant
    return filters or None


def list_subjects() -> None:
    """Show all available subjects from the data directory."""
    from src.metadata_loader import list_available_entries

    entries = list_available_entries()

    table = Table(title="Available Data Entries")
    table.add_column("#", style="dim")
    table.add_column("Subject", style="cyan")
    table.add_column("Kelas", style="green")
    table.add_column("Difficulty", style="magenta")
    table.add_column("Variant", style="bright_blue")
    table.add_column("Sub Bab", style="white")

    for i, entry in enumerate(entries, 1):
        table.add_row(
            str(i),
            entry["subject"],
            entry["kelas"],
            entry["difficulty"],
            entry["variant"],
            entry["sub_bab"],
        )

    console.print(table)
    console.print(
        f"\n[dim]Total: {len(entries)} entries[/]\n"
        "\n[dim]Filter examples:[/]\n"
        '  --subject "Bahasa Indonesia"\n'
        '  --kelas "Kelas 10"\n'
        '  --jenjang SMA\n'
        '  --difficulty Low\n'
        '  --variant 1\n'
        '  --subject IPS --difficulty Mid'
    )


def list_schemas() -> None:
    """Show all registered schemas."""
    table = Table(title="Available Schemas")
    table.add_column("Schema Name", style="cyan")
    table.add_column("File", style="green")
    table.add_column("Default?", style="magenta")

    for name, filename in SCHEMA_PROMPT_FILES.items():
        is_default = "✓" if name == DEFAULT_SCHEMA else ""
        table.add_row(name, filename, is_default)

    console.print(table)
    console.print(
        "\n[dim]To add a new schema:[/]\n"
        "  1. Create a new .md file in instruction/\n"
        "  2. Register it in src/config.py → SCHEMA_PROMPT_FILES\n"
        "  3. Use --schema <name> on the CLI"
    )


def load_classification_map() -> dict:
    from src.config import PROJECT_ROOT
    import json
    path = PROJECT_ROOT / "data" / "schema_classification.json"
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dry_run(
    schemas: list[str] | None,
    filters: dict | None,
    test_mode: bool,
    auto_route: bool = False,
    limit: int | None = None,
) -> None:
    """Show what would be generated without calling the API."""
    from src.metadata_loader import iter_entries
    from src.models import MODEL, TEMPERATURE, MAX_TOKENS

    schemas_to_run = schemas or [DEFAULT_SCHEMA]
    classification_map = {}
    if auto_route:
        classification_map = load_classification_map()
        if not classification_map:
            console.print("[yellow]⚠ Warning: data/schema_classification.json not found. Run classification script first. Fallback to default schemas.[/]")

    console.print(
        Panel(
            "[bold yellow]DRY RUN -- No API calls will be made[/]",
            style="yellow",
            expand=False,
        )
    )

    console.print(f"\n[bold]Model:[/] {MODEL}")
    console.print(f"[bold]Temperature:[/] {TEMPERATURE}")
    console.print(f"[bold]Max tokens:[/] {MAX_TOKENS}")
    console.print(f"[bold]Test mode:[/] {'ON' if test_mode else 'OFF'}")
    if auto_route:
        console.print("[bold]Schemas:[/] Dynamic routing from data/schema_classification.json")
    else:
        console.print(f"[bold]Schemas:[/] {', '.join(schemas_to_run)}")
    
    if filters:
        for key, vals in filters.items():
            console.print(f"[bold]Filter {key}:[/] {', '.join(vals)}")
    else:
        console.print("[bold]Filters:[/] PILOT_SUBJECTS from config")
    console.print()

    entries = list(iter_entries(test_mode=test_mode, filters=filters))
    if limit is not None:
        entries = entries[:limit]

    table = Table(title="Generation Plan")
    table.add_column("Schema", style="cyan")
    table.add_column("Subject", style="yellow")
    table.add_column("Kelas", style="green")
    table.add_column("Difficulty", style="magenta")
    table.add_column("Variant", style="bright_blue")
    table.add_column("Sub Bab", style="white")

    total_calls = 0
    if auto_route and classification_map:
        for _path, entry in entries:
            subject = entry.get("mata_pelajaran", "")
            sub_bab = entry.get("sub_bab", "")
            difficulty = entry.get("difficulty", "")
            map_key = f"{subject} || {sub_bab} || {difficulty}"
            
            schema_info = classification_map.get(map_key, {})
            schema = schema_info.get("schema")
            if not schema:
                # Default fallback
                if difficulty == "Low":
                    schema = "match_and_place"
                elif difficulty == "Mid":
                    schema = "concept_map_assembler"
                else:
                    schema = "step_by_step_simulator"
            
            table.add_row(
                schema,
                subject,
                entry.get("kelas", ""),
                difficulty,
                entry.get("variant", ""),
                sub_bab,
            )
            total_calls += 1
    else:
        for schema in schemas_to_run:
            for _path, entry in entries:
                table.add_row(
                    schema,
                    entry.get("mata_pelajaran", ""),
                    entry.get("kelas", ""),
                    entry.get("difficulty", ""),
                    entry.get("variant", ""),
                    entry.get("sub_bab", ""),
                )
                total_calls += 1

    console.print(table)
    console.print(f"\n[bold]Total API calls:[/] {total_calls}")


def main() -> None:
    args = parse_args()

    console.print(
        Panel(
            "[bold]Game Design Generator[/]",
            style="bright_blue",
            expand=False,
        )
    )

    if args.list_subjects:
        list_subjects()
        return

    if args.list_schemas:
        list_schemas()
        return

    filters = _build_filters(args)
    schemas = args.schema  # None or list of schema names

    if args.dry_run:
        dry_run(schemas, filters, args.test, args.auto_route, args.limit)
        return

    from src.pipeline import NetworkAbort, run_pipeline

    try:
        run_pipeline(
            schemas=schemas,
            filters=filters,
            test_mode=args.test,
            fail_fast_network=args.fail_fast_network,
            auto_route=args.auto_route,
            all_schema_pipeline=args.all_schema_pipeline,
            all_schema_v2_pipeline=args.all_schema_v2_pipeline,
            limit=args.limit,
        )
    except NetworkAbort as exc:
        console.print(
            Panel(
                f"[bold red]Aborted due to network error[/]\n{exc}",
                style="red",
                expand=False,
            )
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
