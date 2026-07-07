"""
Pipeline — orchestrates the game design generation workflow.

For each input JSON file:
  1. Load entry (jenjang, kelas, mata_pelajaran, bab_judul, sub_bab,
                 difficulty, bacaan, atps)
  2. Build user prompt (system_prompt + schema + input fields)
  3. Call OpenRouter API
  4. Parse JSON response
  5. Save output as a JSON record with metadata
"""

from __future__ import annotations

import json
import logging
import re
import time
import uuid
from pathlib import Path
from datetime import datetime, timezone

import httpx
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from src.client import call_with_delay, OpenRouterError
from src.config import (
    CHARS_PER_TOKEN,
    DEFAULT_SCHEMA,
    MAX_SEQ_LENGTH,
    OPENROUTER_MODEL,
    OUTPUT_DIR,
    PROMPT_VERSION,
    RESERVED_RESPONSE_TOKENS,
    SYSTEM_PROMPT_VERSION,
    TEMPERATURE,
    MAX_TOKENS,
)
from src.metadata_loader import iter_entries
from src.prompt_builder import (
    build_user_prompt,
    build_user_prompt_data_only,
    build_user_prompt_v2,
    load_system_prompt,
    load_all_schema_system_prompt,
    load_all_schema_v2_system_prompt,
)

import sys
console = Console(file=open(sys.stdout.fileno(), mode='w', encoding='utf-8', closefd=False, buffering=1))


class NetworkAbort(RuntimeError):
    """Raised when fail-fast is enabled and a network error occurs."""


# ── Logging Setup ──────────────────────────────────────────────────────
LOGS_DIR = Path("logs")
LOGS_DIR.mkdir(exist_ok=True)

DEBUG_LOG = LOGS_DIR / "debug.log"
ERROR_LOG = LOGS_DIR / "error.log"


def log_debug(msg: str) -> None:
    with open(DEBUG_LOG, "a", encoding="utf-8") as f:
        timestamp = datetime.now().isoformat()
        f.write(f"[{timestamp}] {msg}\n")


def log_error(msg: str) -> None:
    with open(ERROR_LOG, "a", encoding="utf-8") as f:
        timestamp = datetime.now().isoformat()
        f.write(f"[{timestamp}] {msg}\n")


def save_raw_response(schema: str, sub_bab: str, response: str) -> str:
    """Save raw response to a file for manual inspection if parsing fails."""
    raw_dir = LOGS_DIR / "raw_responses"
    import os
    if os.name == 'nt':
        os.makedirs(f"\\\\?\\{raw_dir.resolve()}", exist_ok=True)
    else:
        raw_dir.mkdir(exist_ok=True)
    filename = (
        f"{schema}_{re.sub(r'[^a-z0-9]', '_', sub_bab.lower())}"
        f"_{int(time.time())}.txt"
    )
    target_path = raw_dir / filename
    target_path_str = f"\\\\?\\{target_path.resolve()}" if os.name == 'nt' else target_path
    with open(target_path_str, "w", encoding="utf-8") as f:
        f.write(response)
    return str(raw_dir / filename)



# ── Helpers ────────────────────────────────────────────────────────────

def _safe_filename(text: str) -> str:
    return re.sub(r"[^\w\-]", "_", text).strip("_")


def _find_existing_output(entry: dict) -> Path | None:
    """
    Find if any file matches output/{subject}/{difficulty}/{sub_bab}_*.json.
    """
    subject      = _safe_filename(entry.get("mata_pelajaran", "Unknown"))
    difficulty   = _safe_filename(entry.get("difficulty", "Unknown"))
    sub_bab_safe = _safe_filename(entry.get("sub_bab", "unknown"))

    dir_path = (OUTPUT_DIR / subject / difficulty).resolve()
    if not dir_path.exists():
        return None

    import glob
    import os
    pattern = str(dir_path / f"{sub_bab_safe}_*.json")
    if os.name == 'nt':
        resolved_pattern = f"\\\\?\\{os.path.abspath(pattern)}"
        matches = glob.glob(resolved_pattern)
    else:
        matches = glob.glob(pattern)

    if matches:
        return Path(matches[0])
    return None


def _output_path(
    entry: dict,
    game_type: str,
) -> Path:
    """
    Build the output file path for a given entry and game_type.

    Structure:
      output/{subject}/{difficulty}/{sub_bab}_{game_type}.json

    Example:
      output/Bahasa Indonesia/Low/Membandingkan_Informasi_yang_Akurat_dalam_Laporan_Hasil_Observasi_match_and_place.json
    """
    subject      = _safe_filename(entry.get("mata_pelajaran", "Unknown"))
    difficulty   = _safe_filename(entry.get("difficulty", "Unknown"))
    sub_bab_safe = _safe_filename(entry.get("sub_bab", "unknown"))
    game_type_safe = _safe_filename(game_type)

    dir_path = (OUTPUT_DIR / subject / difficulty).resolve()
    import os
    if os.name == 'nt':
        os.makedirs(f"\\\\?\\{dir_path}", exist_ok=True)
    else:
        dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path / f"{sub_bab_safe}_{game_type_safe}.json"



def _extract_json_from_response(response: str) -> str:
    """
    Extract JSON from response.
    Supports markdown blocks or raw JSON string.
    """
    # Markdown code block
    code_pattern = r"```json\s*(.*?)\s*```"
    match = re.search(code_pattern, response, re.DOTALL)
    if match:
        return match.group(1).strip()

    # Raw braces/brackets
    start_brace = response.find("{")
    start_bracket = response.find("[")

    start, end = -1, -1
    if start_brace != -1 and start_bracket != -1:
        if start_brace < start_bracket:
            start, end = start_brace, response.rfind("}")
        else:
            start, end = start_bracket, response.rfind("]")
    elif start_brace != -1:
        start, end = start_brace, response.rfind("}")
    elif start_bracket != -1:
        start, end = start_bracket, response.rfind("]")

    if start != -1 and end != -1 and end > start:
        return response[start: end + 1]

    return response.strip()


def _fix_json_escapes(s: str) -> str:
    """
    Fix invalid backslash escapes in a JSON string before parsing.

    LLMs frequently output LaTeX commands like \\cdot, \\times, \\approx
    with only a single backslash, which are invalid JSON escape sequences.
    """
    result = []
    i = 0
    n = len(s)
    while i < n:
        if s[i] == '\\':
            if i + 1 < n:
                next_char = s[i + 1]
                if next_char in ('"', '/', 'b', 'f', 'n', 'r', 't'):
                    result.append(s[i])
                    result.append(next_char)
                    i += 2
                elif next_char == '\\':
                    result.append('\\')
                    result.append('\\')
                    i += 2
                elif next_char == 'u':
                    if i + 5 < n and re.match(r'[0-9a-fA-F]{4}', s[i + 2:i + 6]):
                        result.append(s[i:i + 6])
                        i += 6
                    else:
                        result.append('\\\\')
                        i += 1
                else:
                    result.append('\\\\')
                    i += 1
            else:
                result.append('\\\\')
                i += 1
        else:
            result.append(s[i])
            i += 1
    return ''.join(result)


def _fix_json_syntax(s: str) -> str:
    """
    Fix common LLM JSON syntax errors:
    1. Missing commas between properties on consecutive lines.
    2. Trailing commas before closing braces/brackets.
    """
    import re
    # Match a value or closing brace/bracket, followed by a newline, followed by a key:
    pattern_missing_comma = r'("[^"\\]*(?:\\.[^"\\]*)*"|true|false|null|\d+|[\}\]])\s*\n\s*("[a-zA-Z0-9_-]+"\s*:)'
    s = re.sub(pattern_missing_comma, r'\1,\n\2', s)
    
    # Fix trailing commas before closing braces/brackets
    s = re.sub(r',\s*([\]\}])', r'\1', s)
    
    return s


def _already_done(output_file: Path) -> bool:
    """Check if the output file already exists (resume-safe)."""
    import os
    if os.name == 'nt':
        return os.path.exists(f"\\\\?\\{output_file.resolve()}")
    return output_file.exists()



def _build_concise_user_prompt(entry: dict, schema: str, system_prompt: str) -> str:
    """
    Build a shorter prompt for retry when response exceeds the token budget.
    Uses 60% of the normal reading-content budget.
    """
    import src.config as _cfg
    original_max = _cfg.MAX_SEQ_LENGTH
    _cfg.MAX_SEQ_LENGTH = int(original_max * 0.6)
    try:
        prompt = build_user_prompt(entry, schema)
    finally:
        _cfg.MAX_SEQ_LENGTH = original_max

    concise_instruction = (
        "\n\n[SPECIAL INSTRUCTION]\n"
        "Generate a concise but complete game design. "
        "Prioritize schema completeness over quantity of items."
    )
    return prompt + concise_instruction


# ── Core Pipeline ──────────────────────────────────────────────────────

def run_generation(
    schema: str = DEFAULT_SCHEMA,
    *,
    test_mode: bool = False,
    filters: dict | None = None,
    fail_fast_network: bool = False,
    auto_route: bool = False,
    limit: int | None = None,
) -> dict[str, int]:
    """
    Run the full game design generation for a given schema (or dynamically routed schemas).

    Parameters
    ----------
    schema : str
        Schema name key (e.g. "matching_pairs"). Ignored if auto_route is True.
    test_mode : bool
        If True, only process the first entry per subject.
    filters : dict | None
        CLI filter dict (subject, kelas, jenjang, difficulty, variant).
    fail_fast_network : bool
        If True, raise NetworkAbort on the first network error.
    auto_route : bool
        If True, dynamically resolve schemas using data/schema_classification.json.
    """
    system_prompt = load_system_prompt()

    stats = {"generated": 0, "skipped": 0, "failed": 0}

    classification_map = {}
    if auto_route:
        from src.config import PROJECT_ROOT
        path = PROJECT_ROOT / "data" / "schema_classification.json"
        if path.exists():
            with open(path, encoding="utf-8") as f:
                classification_map = json.load(f)

    console.print(
        Panel(
            f"[bold]Schema Selection:[/] {'Auto-routed' if auto_route else schema}  │  "
            f"[bold]Test mode:[/] {'ON' if test_mode else 'OFF'}",
            style="cyan",
            expand=False,
        )
    )

    entries = list(iter_entries(test_mode=test_mode, filters=filters))
    if limit is not None:
        entries = entries[:limit]

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        pbar_title = "Auto-routing" if auto_route else f"{schema}"
        pbar = progress.add_task(f"[{pbar_title}]", total=len(entries))

        for source_path, entry in entries:
            sub_bab  = entry.get("sub_bab", "unknown")
            mapel    = entry.get("mata_pelajaran", "unknown")
            diff     = entry.get("difficulty", "?")
            variant  = entry.get("variant", "0")

            # Determine schema for this entry
            current_schema = schema
            if auto_route:
                map_key = f"{mapel} || {sub_bab} || {diff}"
                schema_info = classification_map.get(map_key, {})
                resolved = schema_info.get("schema")
                if resolved:
                    current_schema = resolved
                else:
                    # Default fallback based on difficulty rules
                    if diff == "Low":
                        current_schema = "match_and_place"
                    elif diff == "Mid":
                        current_schema = "concept_map_assembler"
                    else:
                        current_schema = "step_by_step_simulator"

            existing_file = _find_existing_output(entry)
            if existing_file:
                stats["skipped"] += 1
                progress.advance(pbar)
                continue

            output_file = _output_path(entry, current_schema)

            progress.update(
                pbar,
                description=f"[{current_schema}] {mapel} | {sub_bab} (v{variant}, {diff})",
            )

            try:
                user_prompt = build_user_prompt(entry, current_schema)

                # Call OpenRouter
                raw_response = call_with_delay(
                    system_prompt,
                    user_prompt,
                    json_mode=True,
                )

                extracted_str = _extract_json_from_response(raw_response)
                extracted_str = _fix_json_escapes(extracted_str)
                extracted_str = _fix_json_syntax(extracted_str)

                # Parse JSON
                try:
                    response_data = json.loads(extracted_str)
                    needs_retry = False
                except json.JSONDecodeError as e:
                    console.print(
                        f"  [yellow]⚠[/]  {mapel} / {sub_bab} — "
                        f"JSON Parse Error (likely truncated), retrying with concise prompt..."
                    )
                    log_debug(
                        f"JSON Parse Error for {mapel}/{sub_bab}: {e}. Retrying with concise prompt."
                    )
                    needs_retry = True

                # ── Token budget tracking ──
                if not needs_retry:
                    response_str = json.dumps(response_data, ensure_ascii=False)
                    total_chars = (
                        len(system_prompt) + len(user_prompt) + len(response_str)
                    )
                    est_total_tokens = int(total_chars / CHARS_PER_TOKEN)
                    exceeds_budget = est_total_tokens > MAX_SEQ_LENGTH
                    needs_retry = exceeds_budget
                else:
                    est_total_tokens = -1
                    exceeds_budget = False

                # ── Retry with concise prompt if over budget or parse failed ──
                if needs_retry:
                    if not exceeds_budget:
                        # Log if it was a JSON decode error retry
                        log_debug(f"Retrying {mapel}/{sub_bab} due to initial JSON Parse Error.")
                    else:
                        console.print(
                            f"  [yellow]⚠[/]  {mapel} / {sub_bab} — "
                            f"~{est_total_tokens} tok [yellow]EXCEEDS {MAX_SEQ_LENGTH}, "
                            f"retrying with concise prompt...[/]"
                        )
                        log_debug(
                            f"Budget exceeded for {mapel}/{sub_bab}: "
                            f"{est_total_tokens} tok > {MAX_SEQ_LENGTH}. Retrying."
                        )

                    concise_prompt = _build_concise_user_prompt(
                        entry, current_schema, system_prompt
                    )
                    raw_response_2 = call_with_delay(
                        system_prompt, concise_prompt, json_mode=True
                    )
                    extracted_str_2 = _extract_json_from_response(raw_response_2)
                    extracted_str_2 = _fix_json_escapes(extracted_str_2)
                    extracted_str_2 = _fix_json_syntax(extracted_str_2)

                    try:
                        response_data_2 = json.loads(extracted_str_2)
                    except json.JSONDecodeError as e:
                        path = save_raw_response(current_schema, sub_bab, raw_response_2)
                        log_error(
                            f"JSON Parse Error on retry for {mapel}/{sub_bab}: {e}. "
                            f"Raw saved to {path}"
                        )
                        raise e

                    response_str_2 = json.dumps(response_data_2, ensure_ascii=False)
                    total_chars_2 = (
                        len(system_prompt) + len(concise_prompt) + len(response_str_2)
                    )
                    est_total_tokens_2 = int(total_chars_2 / CHARS_PER_TOKEN)
                    exceeds_budget_2 = est_total_tokens_2 > MAX_SEQ_LENGTH

                    if not exceeds_budget_2:
                        console.print(
                            f"  [green]✓[/]  Retry OK: ~{est_total_tokens_2} tok"
                        )
                    else:
                        console.print(
                            f"  [red]✗[/]  Retry still exceeds: "
                            f"~{est_total_tokens_2} tok. Saving with flag."
                        )
                        log_error(
                            f"Budget still exceeded after retry for "
                            f"{mapel}/{sub_bab}: {est_total_tokens_2} tok"
                        )

                    response_data = response_data_2
                    response_str = response_str_2
                    user_prompt = concise_prompt
                    est_total_tokens = est_total_tokens_2
                    exceeds_budget = exceeds_budget_2

                # ── Build output record ──
                now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                assistant_str = json.dumps(response_data, ensure_ascii=False)
                contains_md_leak = "```" in assistant_str

                record = {
                    "system": system_prompt,
                    "user": user_prompt,
                    "assistant": response_data,
                    "metadata": {
                        "id": str(uuid.uuid4()),
                        "provider": "openrouter",
                        "model": OPENROUTER_MODEL,
                        "created_at": now_utc,
                        "schema": current_schema,
                        "jenjang":         entry.get("jenjang", ""),
                        "kelas":           entry.get("kelas", ""),
                        "mata_pelajaran":  mapel,
                        "bab_judul":       entry.get("bab_judul", ""),
                        "sub_bab":         sub_bab,
                        "difficulty":      diff,
                        "variant":         variant,
                        "source_file":     Path(source_path).name
                                           if isinstance(source_path, (str, Path))
                                           else str(source_path),
                        "prompt_version":        PROMPT_VERSION,
                        "system_prompt_version": SYSTEM_PROMPT_VERSION,
                        "atps_available": bool(entry.get("atps", "").strip()),
                        "atps":           entry.get("atps", "").strip(),
                        "generation_config": {
                            "temperature": TEMPERATURE,
                            "max_tokens":  MAX_TOKENS,
                        },
                        "est_tokens": {
                            "system":         int(len(system_prompt) / CHARS_PER_TOKEN),
                            "user":           int(len(user_prompt) / CHARS_PER_TOKEN),
                            "assistant":      int(len(assistant_str) / CHARS_PER_TOKEN),
                            "total":          est_total_tokens,
                            "max_seq_length": MAX_SEQ_LENGTH,
                            "exceeds_budget": exceeds_budget,
                        },
                        "quality_flags": {
                            "valid_json":              True,
                            "contains_markdown_leak":  contains_md_leak,
                        },
                    },
                }

                import os
                target_path_str = f"\\\\?\\{output_file.resolve()}" if os.name == 'nt' else output_file
                with open(target_path_str, "w", encoding="utf-8") as f:
                    json.dump(record, f, ensure_ascii=False, indent=2)


                token_info = f"~{est_total_tokens} tok"
                if exceeds_budget:
                    console.print(
                        f"  [yellow]⚠[/]  {mapel} / {sub_bab} (v{variant}) — "
                        f"{token_info} [yellow]EXCEEDS {MAX_SEQ_LENGTH} (saved with flag)[/]"
                    )
                else:
                    console.print(
                        f"  [green]✓[/]  {mapel} / {sub_bab} (v{variant}) — "
                        f"{diff} | {token_info}"
                    )
                stats["generated"] += 1

            except Exception as exc:
                log_error(
                    f"Failed {mapel}/{sub_bab} (v{variant}): "
                    f"{type(exc).__name__}: {exc}"
                )
                console.print(
                    f"  [red]✗  {mapel} / {sub_bab} (v{variant}) — "
                    f"{type(exc).__name__}: {exc}[/]"
                )
                stats["failed"] += 1

                if fail_fast_network and isinstance(exc, httpx.RequestError):
                    raise NetworkAbort(
                        f"Network error while calling OpenRouter: "
                        f"{type(exc).__name__}: {exc}"
                    ) from exc

            progress.advance(pbar)

    return stats

def run_generation_all_schema(
    *,
    test_mode: bool = False,
    filters: dict | None = None,
    fail_fast_network: bool = False,
    limit: int | None = None,
) -> dict[str, int]:
    """
    Alternative pipeline: ``all_schema`` variant.

    Differences from ``run_generation``:
    - **System prompt**: ``instruction/system_prompt_all_schema.md``
      (contains role, rules, design principles, steps, strict-output rules,
       self-validation checklist, AND every schema definition).
    - **User prompt**: data-only ``[INPUT]`` block — no ``[SCHEMA]`` section.
    - Schema routing is not applicable; the LLM selects the schema from the
      system prompt based on difficulty / subbab nature.

    Output files land in
    ``output/{subject}/{bab}/{subbab}/all_schema/{variant}.json``.
    """
    system_prompt = load_all_schema_system_prompt()
    pipeline_label = "all_schema"

    stats = {"generated": 0, "skipped": 0, "failed": 0}

    console.print(
        Panel(
            f"[bold]Pipeline:[/] all_schema  │  "
            f"[bold]Test mode:[/] {'ON' if test_mode else 'OFF'}",
            style="magenta",
            expand=False,
        )
    )

    entries = list(iter_entries(test_mode=test_mode, filters=filters))
    if limit is not None:
        entries = entries[:limit]

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        pbar = progress.add_task(f"[{pipeline_label}]", total=len(entries))

        for source_path, entry in entries:
            sub_bab = entry.get("sub_bab", "unknown")
            mapel   = entry.get("mata_pelajaran", "unknown")
            diff    = entry.get("difficulty", "?")
            variant = entry.get("variant", "0")

            existing_file = _find_existing_output(entry)
            if existing_file:
                stats["skipped"] += 1
                progress.advance(pbar)
                continue

            progress.update(
                pbar,
                description=f"[{pipeline_label}] {mapel} | {sub_bab} (v{variant}, {diff})",
            )

            try:
                user_prompt = build_user_prompt_data_only(entry)

                # Call OpenRouter
                raw_response = call_with_delay(
                    system_prompt,
                    user_prompt,
                    json_mode=True,
                )

                extracted_str = _extract_json_from_response(raw_response)
                extracted_str = _fix_json_escapes(extracted_str)
                extracted_str = _fix_json_syntax(extracted_str)

                # Parse JSON
                try:
                    response_data = json.loads(extracted_str)
                    needs_retry = False
                except json.JSONDecodeError as e:
                    console.print(
                        f"  [yellow]⚠[/]  {mapel} / {sub_bab} — "
                        f"JSON Parse Error (likely truncated), retrying with concise prompt..."
                    )
                    log_debug(
                        f"JSON Parse Error for {mapel}/{sub_bab}: {e}. Retrying with concise prompt."
                    )
                    needs_retry = True

                # ── Token budget tracking ──
                if not needs_retry:
                    response_str = json.dumps(response_data, ensure_ascii=False)
                    total_chars = (
                        len(system_prompt) + len(user_prompt) + len(response_str)
                    )
                    est_total_tokens = int(total_chars / CHARS_PER_TOKEN)
                    exceeds_budget = est_total_tokens > MAX_SEQ_LENGTH
                    needs_retry = exceeds_budget
                else:
                    est_total_tokens = -1
                    exceeds_budget = False

                # ── Retry with a tighter reading-content budget ──
                if needs_retry:
                    if not exceeds_budget:
                        log_debug(f"Retrying {mapel}/{sub_bab} due to initial JSON Parse Error.")
                    else:
                        console.print(
                            f"  [yellow]⚠[/]  {mapel} / {sub_bab} — "
                            f"~{est_total_tokens} tok [yellow]EXCEEDS {MAX_SEQ_LENGTH}, "
                            f"retrying with concise prompt...[/]"
                        )
                        log_debug(
                            f"Budget exceeded for {mapel}/{sub_bab}: "
                            f"{est_total_tokens} tok > {MAX_SEQ_LENGTH}. Retrying."
                        )

                    # Build a shorter variant of the data-only prompt
                    import src.config as _cfg
                    original_max = _cfg.MAX_SEQ_LENGTH
                    _cfg.MAX_SEQ_LENGTH = int(original_max * 0.6)
                    try:
                        concise_prompt = build_user_prompt_data_only(entry)
                    finally:
                        _cfg.MAX_SEQ_LENGTH = original_max
                    concise_prompt += (
                        "\n\n[SPECIAL INSTRUCTION]\n"
                        "Generate a concise but complete game design. "
                        "Prioritize schema completeness over quantity of items."
                    )

                    raw_response_2 = call_with_delay(
                        system_prompt, concise_prompt, json_mode=True
                    )
                    extracted_str_2 = _extract_json_from_response(raw_response_2)
                    extracted_str_2 = _fix_json_escapes(extracted_str_2)
                    extracted_str_2 = _fix_json_syntax(extracted_str_2)

                    try:
                        response_data_2 = json.loads(extracted_str_2)
                    except json.JSONDecodeError as e:
                        path = save_raw_response(pipeline_label, sub_bab, raw_response_2)
                        log_error(
                            f"JSON Parse Error on retry for {mapel}/{sub_bab}: {e}. "
                            f"Raw saved to {path}"
                        )
                        raise e

                    response_str_2 = json.dumps(response_data_2, ensure_ascii=False)
                    total_chars_2 = (
                        len(system_prompt) + len(concise_prompt) + len(response_str_2)
                    )
                    est_total_tokens_2 = int(total_chars_2 / CHARS_PER_TOKEN)
                    exceeds_budget_2 = est_total_tokens_2 > MAX_SEQ_LENGTH

                    if not exceeds_budget_2:
                        console.print(f"  [green]✓[/]  Retry OK: ~{est_total_tokens_2} tok")
                    else:
                        console.print(
                            f"  [red]✗[/]  Retry still exceeds: "
                            f"~{est_total_tokens_2} tok. Saving with flag."
                        )
                        log_error(
                            f"Budget still exceeded after retry for "
                            f"{mapel}/{sub_bab}: {est_total_tokens_2} tok"
                        )

                    response_data = response_data_2
                    response_str = response_str_2
                    user_prompt = concise_prompt
                    est_total_tokens = est_total_tokens_2
                    exceeds_budget = exceeds_budget_2

                # Determine game_type from assistant response
                game_type = "unknown"
                if isinstance(response_data, list) and len(response_data) > 0:
                    first_item = response_data[0]
                    if isinstance(first_item, dict) and first_item.get("game_type"):
                        game_type = first_item.get("game_type")
                elif isinstance(response_data, dict) and response_data.get("game_type"):
                    game_type = response_data.get("game_type")

                output_file = _output_path(entry, game_type)

                # ── Build output record ──
                now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                assistant_str = json.dumps(response_data, ensure_ascii=False)
                contains_md_leak = "```" in assistant_str

                record = {
                    "system": system_prompt,
                    "user": user_prompt,
                    "assistant": response_data,
                    "metadata": {
                        "id": str(uuid.uuid4()),
                        "provider": "openrouter",
                        "model": OPENROUTER_MODEL,
                        "created_at": now_utc,
                        "pipeline": pipeline_label,
                        "jenjang":         entry.get("jenjang", ""),
                        "kelas":           entry.get("kelas", ""),
                        "mata_pelajaran":  mapel,
                        "bab_judul":       entry.get("bab_judul", ""),
                        "sub_bab":         sub_bab,
                        "difficulty":      diff,
                        "variant":         variant,
                        "source_file":     Path(source_path).name
                                           if isinstance(source_path, (str, Path))
                                           else str(source_path),
                        "prompt_version":        PROMPT_VERSION,
                        "system_prompt_version": SYSTEM_PROMPT_VERSION,
                        "atps_available": bool(entry.get("atps", "").strip()),
                        "atps":           entry.get("atps", "").strip(),
                        "generation_config": {
                            "temperature": TEMPERATURE,
                            "max_tokens":  MAX_TOKENS,
                        },
                        "est_tokens": {
                            "system":         int(len(system_prompt) / CHARS_PER_TOKEN),
                            "user":           int(len(user_prompt) / CHARS_PER_TOKEN),
                            "assistant":      int(len(assistant_str) / CHARS_PER_TOKEN),
                            "total":          est_total_tokens,
                            "max_seq_length": MAX_SEQ_LENGTH,
                            "exceeds_budget": exceeds_budget,
                        },
                        "quality_flags": {
                            "valid_json":              True,
                            "contains_markdown_leak":  contains_md_leak,
                        },
                    },
                }

                import os
                target_path_str = f"\\\\?\\{output_file.resolve()}" if os.name == 'nt' else output_file
                with open(target_path_str, "w", encoding="utf-8") as f:
                    json.dump(record, f, ensure_ascii=False, indent=2)

                token_info = f"~{est_total_tokens} tok"
                if exceeds_budget:
                    console.print(
                        f"  [yellow]⚠[/]  {mapel} / {sub_bab} (v{variant}) — "
                        f"{token_info} [yellow]EXCEEDS {MAX_SEQ_LENGTH} (saved with flag)[/]"
                    )
                else:
                    console.print(
                        f"  [green]✓[/]  {mapel} / {sub_bab} (v{variant}) — "
                        f"{diff} | {token_info}"
                    )
                stats["generated"] += 1

            except Exception as exc:
                log_error(
                    f"Failed {mapel}/{sub_bab} (v{variant}): "
                    f"{type(exc).__name__}: {exc}"
                )
                console.print(
                    f"  [red]✗  {mapel} / {sub_bab} (v{variant}) — "
                    f"{type(exc).__name__}: {exc}[/]"
                )
                stats["failed"] += 1

                if fail_fast_network and isinstance(exc, httpx.RequestError):
                    raise NetworkAbort(
                        f"Network error while calling OpenRouter: "
                        f"{type(exc).__name__}: {exc}"
                    ) from exc

            progress.advance(pbar)

    return stats


def run_generation_all_schema_v2(
    *,
    test_mode: bool = False,
    filters: dict | None = None,
    fail_fast_network: bool = False,
    limit: int | None = None,
) -> dict[str, int]:
    """
    Alternative pipeline: ``all_schema_v2`` variant.

    Differences from ``run_generation_all_schema``:
    - **System prompt**: ``instruction/system_prompt_all_schema_v2.md``
      (compact role + design principles + output rules — no embedded schemas).
    - **User prompt**: difficulty-specific file
      (``user_prompt_low.md`` / ``user_prompt_mid.md`` / ``user_prompt_high.md``)
      prepended before the ``[INPUT]`` data block.
      The difficulty-specific file carries the GAME_TYPE_RULE and the relevant
      schema definitions for that tier.

    Output files land in
    ``output/{subject}/{bab}/{subbab}/all_schema_v2/{variant}.json``.
    """
    system_prompt = load_all_schema_v2_system_prompt()
    pipeline_label = "all_schema_v2"

    stats = {"generated": 0, "skipped": 0, "failed": 0}

    console.print(
        Panel(
            f"[bold]Pipeline:[/] all_schema_v2  │  "
            f"[bold]Test mode:[/] {'ON' if test_mode else 'OFF'}",
            style="blue",
            expand=False,
        )
    )

    entries = list(iter_entries(test_mode=test_mode, filters=filters))
    if limit is not None:
        entries = entries[:limit]

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        pbar = progress.add_task(f"[{pipeline_label}]", total=len(entries))

        for source_path, entry in entries:
            sub_bab = entry.get("sub_bab", "unknown")
            mapel   = entry.get("mata_pelajaran", "unknown")
            diff    = entry.get("difficulty", "?")
            variant = entry.get("variant", "0")

            existing_file = _find_existing_output(entry)
            if existing_file:
                stats["skipped"] += 1
                progress.advance(pbar)
                continue

            progress.update(
                pbar,
                description=f"[{pipeline_label}] {mapel} | {sub_bab} (v{variant}, {diff})",
            )

            try:
                user_prompt = build_user_prompt_v2(entry)

                # Call OpenRouter
                raw_response = call_with_delay(
                    system_prompt,
                    user_prompt,
                    json_mode=True,
                )

                extracted_str = _extract_json_from_response(raw_response)
                extracted_str = _fix_json_escapes(extracted_str)
                extracted_str = _fix_json_syntax(extracted_str)

                # Parse JSON
                try:
                    response_data = json.loads(extracted_str)
                    needs_retry = False
                except json.JSONDecodeError as e:
                    console.print(
                        f"  [yellow]⚠[/]  {mapel} / {sub_bab} — "
                        f"JSON Parse Error (likely truncated), retrying with concise prompt..."
                    )
                    log_debug(
                        f"JSON Parse Error for {mapel}/{sub_bab}: {e}. Retrying with concise prompt."
                    )
                    needs_retry = True

                # ── Token budget tracking ──
                if not needs_retry:
                    response_str = json.dumps(response_data, ensure_ascii=False)
                    total_chars = (
                        len(system_prompt) + len(user_prompt) + len(response_str)
                    )
                    est_total_tokens = int(total_chars / CHARS_PER_TOKEN)
                    exceeds_budget = est_total_tokens > MAX_SEQ_LENGTH
                    needs_retry = exceeds_budget
                else:
                    est_total_tokens = -1
                    exceeds_budget = False

                # ── Retry with a tighter reading-content budget ──
                if needs_retry:
                    if not exceeds_budget:
                        log_debug(f"Retrying {mapel}/{sub_bab} due to initial JSON Parse Error.")
                    else:
                        console.print(
                            f"  [yellow]⚠[/]  {mapel} / {sub_bab} — "
                            f"~{est_total_tokens} tok [yellow]EXCEEDS {MAX_SEQ_LENGTH}, "
                            f"retrying with concise prompt...[/]"
                        )
                        log_debug(
                            f"Budget exceeded for {mapel}/{sub_bab}: "
                            f"{est_total_tokens} tok > {MAX_SEQ_LENGTH}. Retrying."
                        )

                    # Build a shorter variant of the v2 prompt
                    import src.config as _cfg
                    original_max = _cfg.MAX_SEQ_LENGTH
                    _cfg.MAX_SEQ_LENGTH = int(original_max * 0.6)
                    try:
                        concise_prompt = build_user_prompt_v2(entry)
                    finally:
                        _cfg.MAX_SEQ_LENGTH = original_max
                    concise_prompt += (
                        "\n\n[SPECIAL INSTRUCTION]\n"
                        "Generate a concise but complete game design. "
                        "Prioritize schema completeness over quantity of items."
                    )

                    raw_response_2 = call_with_delay(
                        system_prompt, concise_prompt, json_mode=True
                    )
                    extracted_str_2 = _extract_json_from_response(raw_response_2)
                    extracted_str_2 = _fix_json_escapes(extracted_str_2)
                    extracted_str_2 = _fix_json_syntax(extracted_str_2)

                    try:
                        response_data_2 = json.loads(extracted_str_2)
                    except json.JSONDecodeError as e:
                        path = save_raw_response(pipeline_label, sub_bab, raw_response_2)
                        log_error(
                            f"JSON Parse Error on retry for {mapel}/{sub_bab}: {e}. "
                            f"Raw saved to {path}"
                        )
                        raise e

                    response_str_2 = json.dumps(response_data_2, ensure_ascii=False)
                    total_chars_2 = (
                        len(system_prompt) + len(concise_prompt) + len(response_str_2)
                    )
                    est_total_tokens_2 = int(total_chars_2 / CHARS_PER_TOKEN)
                    exceeds_budget_2 = est_total_tokens_2 > MAX_SEQ_LENGTH

                    if not exceeds_budget_2:
                        console.print(f"  [green]✓[/]  Retry OK: ~{est_total_tokens_2} tok")
                    else:
                        console.print(
                            f"  [red]✗[/]  Retry still exceeds: "
                            f"~{est_total_tokens_2} tok. Saving with flag."
                        )
                        log_error(
                            f"Budget still exceeded after retry for "
                            f"{mapel}/{sub_bab}: {est_total_tokens_2} tok"
                        )

                    response_data = response_data_2
                    response_str = response_str_2
                    user_prompt = concise_prompt
                    est_total_tokens = est_total_tokens_2
                    exceeds_budget = exceeds_budget_2

                # Determine game_type from assistant response
                game_type = "unknown"
                if isinstance(response_data, list) and len(response_data) > 0:
                    first_item = response_data[0]
                    if isinstance(first_item, dict) and first_item.get("game_type"):
                        game_type = first_item.get("game_type")
                elif isinstance(response_data, dict) and response_data.get("game_type"):
                    game_type = response_data.get("game_type")

                output_file = _output_path(entry, game_type)

                # ── Build output record ──
                now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                assistant_str = json.dumps(response_data, ensure_ascii=False)
                contains_md_leak = "```" in assistant_str

                record = {
                    "system": system_prompt,
                    "user": user_prompt,
                    "assistant": response_data,
                    "metadata": {
                        "id": str(uuid.uuid4()),
                        "provider": "openrouter",
                        "model": OPENROUTER_MODEL,
                        "created_at": now_utc,
                        "pipeline": pipeline_label,
                        "jenjang":         entry.get("jenjang", ""),
                        "kelas":           entry.get("kelas", ""),
                        "mata_pelajaran":  mapel,
                        "bab_judul":       entry.get("bab_judul", ""),
                        "sub_bab":         sub_bab,
                        "difficulty":      diff,
                        "variant":         variant,
                        "source_file":     Path(source_path).name
                                           if isinstance(source_path, (str, Path))
                                           else str(source_path),
                        "prompt_version":        PROMPT_VERSION,
                        "system_prompt_version": SYSTEM_PROMPT_VERSION,
                        "atps_available": bool(entry.get("atps", "").strip()),
                        "atps":           entry.get("atps", "").strip(),
                        "generation_config": {
                            "temperature": TEMPERATURE,
                            "max_tokens":  MAX_TOKENS,
                        },
                        "est_tokens": {
                            "system":         int(len(system_prompt) / CHARS_PER_TOKEN),
                            "user":           int(len(user_prompt) / CHARS_PER_TOKEN),
                            "assistant":      int(len(assistant_str) / CHARS_PER_TOKEN),
                            "total":          est_total_tokens,
                            "max_seq_length": MAX_SEQ_LENGTH,
                            "exceeds_budget": exceeds_budget,
                        },
                        "quality_flags": {
                            "valid_json":              True,
                            "contains_markdown_leak":  contains_md_leak,
                        },
                    },
                }

                import os
                target_path_str = f"\\\\?\\{output_file.resolve()}" if os.name == 'nt' else output_file
                with open(target_path_str, "w", encoding="utf-8") as f:
                    json.dump(record, f, ensure_ascii=False, indent=2)

                token_info = f"~{est_total_tokens} tok"
                if exceeds_budget:
                    console.print(
                        f"  [yellow]⚠[/]  {mapel} / {sub_bab} (v{variant}) — "
                        f"{token_info} [yellow]EXCEEDS {MAX_SEQ_LENGTH} (saved with flag)[/]"
                    )
                else:
                    console.print(
                        f"  [green]✓[/]  {mapel} / {sub_bab} (v{variant}) — "
                        f"{diff} | {token_info}"
                    )
                stats["generated"] += 1

            except Exception as exc:
                log_error(
                    f"Failed {mapel}/{sub_bab} (v{variant}): "
                    f"{type(exc).__name__}: {exc}"
                )
                console.print(
                    f"  [red]✗  {mapel} / {sub_bab} (v{variant}) — "
                    f"{type(exc).__name__}: {exc}[/]"
                )
                stats["failed"] += 1

                if fail_fast_network and isinstance(exc, httpx.RequestError):
                    raise NetworkAbort(
                        f"Network error while calling OpenRouter: "
                        f"{type(exc).__name__}: {exc}"
                    ) from exc

            progress.advance(pbar)

    return stats


def run_pipeline(
    schemas: list[str] | None = None,
    *,
    filters: dict | None = None,
    test_mode: bool = False,
    fail_fast_network: bool = False,
    auto_route: bool = False,
    all_schema_pipeline: bool = False,
    all_schema_v2_pipeline: bool = False,
    limit: int | None = None,
) -> None:
    """
    Run game design generation for one or more schemas.

    Parameters
    ----------
    schemas : list[str] | None
        List of schema names to run. If None, runs DEFAULT_SCHEMA only.
    filters : dict | None
        CLI filter dict.
    test_mode : bool
        Process only the first entry per subject.
    fail_fast_network : bool
        Raise NetworkAbort on the first network error.
    auto_route : bool
        If True, dynamically select the natural schema for each entry.
    all_schema_pipeline : bool
        If True, use the alternative pipeline:
          - system prompt = instruction/system_prompt_all_schema.md
          - user prompt   = [INPUT] data only (no [SCHEMA] block)
        Mutually exclusive with auto_route and schema selection.
    all_schema_v2_pipeline : bool
        If True, use the v2 alternative pipeline:
          - system prompt = instruction/system_prompt_all_schema_v2.md
          - user prompt   = user_prompt_{low|mid|high}.md + [INPUT] data block
        Mutually exclusive with all_schema_pipeline, auto_route, and schema selection.
    """
    schemas_to_run = schemas or [DEFAULT_SCHEMA]

    filter_info = "all entries (from PILOT_SUBJECTS config)"
    if filters:
        filter_info = " | ".join(
            [f"{k}: {', '.join(v)}" for k, v in filters.items()]
        )

    console.print(
        Panel(
            f"[bold green]Game Design Generator[/]\n"
            f"Mode: {'Auto-routed' if auto_route else f'Schemas: ' + ', '.join(schemas_to_run)}\n"
            f"Filters: {filter_info}\n"
            f"Test mode: {'ON' if test_mode else 'OFF'}",
            style="green",
            expand=False,
        )
    )

    overall_stats: dict[str, dict[str, int]] = {}
    start_time = time.time()

    if all_schema_v2_pipeline:
        # ── All-schema v2 pipeline ──
        schema_start = time.time()
        stats = run_generation_all_schema_v2(
            test_mode=test_mode,
            filters=filters,
            fail_fast_network=fail_fast_network,
            limit=limit,
        )
        overall_stats["all_schema_v2"] = stats
        elapsed = time.time() - schema_start
        console.print(
            f"\n[bold]📊 All-schema v2 Pipeline:[/] "
            f"✓ {stats['generated']} generated, "
            f"⏭ {stats['skipped']} skipped, "
            f"✗ {stats['failed']} failed "
            f"[dim]({elapsed:.1f}s)[/]\n"
        )
    elif all_schema_pipeline:
        # ── All-schema pipeline ──
        schema_start = time.time()
        stats = run_generation_all_schema(
            test_mode=test_mode,
            filters=filters,
            fail_fast_network=fail_fast_network,
            limit=limit,
        )
        overall_stats["all_schema"] = stats
        elapsed = time.time() - schema_start
        console.print(
            f"\n[bold]📊 All-schema Pipeline:[/] "
            f"✓ {stats['generated']} generated, "
            f"⏭ {stats['skipped']} skipped, "
            f"✗ {stats['failed']} failed "
            f"[dim]({elapsed:.1f}s)[/]\n"
        )
    elif auto_route:
        # For auto-route, we only run one combined generation pass
        schema_start = time.time()
        stats = run_generation(
            test_mode=test_mode,
            filters=filters,
            fail_fast_network=fail_fast_network,
            auto_route=True,
            limit=limit,
        )
        overall_stats["auto_route"] = stats
        elapsed = time.time() - schema_start
        console.print(
            f"\n[bold]📊 Auto-routed Generation Plan:[/] "
            f"✓ {stats['generated']} generated, "
            f"⏭ {stats['skipped']} skipped, "
            f"✗ {stats['failed']} failed "
            f"[dim]({elapsed:.1f}s)[/]\n"
        )
    else:
        for schema in schemas_to_run:
            schema_start = time.time()
            stats = run_generation(
                schema,
                test_mode=test_mode,
                filters=filters,
                fail_fast_network=fail_fast_network,
                auto_route=False,
                limit=limit,
            )
            overall_stats[schema] = stats
            elapsed = time.time() - schema_start
            console.print(
                f"\n[bold]📊 {schema}:[/] "
                f"✓ {stats['generated']} generated, "
                f"⏭ {stats['skipped']} skipped, "
                f"✗ {stats['failed']} failed "
                f"[dim]({elapsed:.1f}s)[/]\n"
            )

    total_elapsed = time.time() - start_time
    console.print(
        Panel(
            f"[bold green]Pipeline complete in {total_elapsed:.1f}s[/]",
            style="green",
            expand=False,
        )
    )
    for schema, s in overall_stats.items():
        console.print(
            f"  {schema:30s}  "
            f"✓ {s['generated']:3d}  "
            f"⏭ {s['skipped']:3d}  "
            f"✗ {s['failed']:3d}"
        )
