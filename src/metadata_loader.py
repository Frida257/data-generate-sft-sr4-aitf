"""
Metadata loader — discovers and reads game design input JSON files.

New data format (data/{Subject}/{variant}/):
  Each file is a single flat JSON object:
  {
    "jenjang": "SMA",
    "kelas": "Kelas 10",
    "mata_pelajaran": "Bahasa Indonesia",
    "bab_judul": "...",
    "sub_bab": "...",
    "difficulty": "Low",
    "bacaan": {
      "judul_utama": "...",
      "konten_markdown": "..."
    },
    "atps": "..."
  }

Directory structure:
  data/
    {Subject}/          ← top-level subject folder (e.g. "Bahasa Indonesia")
      {variant}/        ← variant number folder (e.g. "1", "2", "3")
        {n}_chunks_{sub_bab}.json
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Generator

from rich.console import Console

# pyrefly: ignore [missing-import]
from src.config import METADATA_DIR, PILOT_SUBJECTS

import sys
console = Console(file=open(sys.stdout.fileno(), mode='w', encoding='utf-8', closefd=False, buffering=1))


def discover_data_files(subject_filter: list[str] | None = None) -> list[Path]:
    """
    Walk the METADATA_DIR tree and return all .json files.

    Respects PILOT_SUBJECTS from config unless overridden by subject_filter.
    Returns a sorted list for deterministic ordering.
    """
    if not METADATA_DIR.exists():
        raise FileNotFoundError(
            f"Data directory not found: {METADATA_DIR}\n"
            "Check METADATA_DIR in src/config.py"
        )

    # Determine which subjects to include
    subjects_to_scan = subject_filter or PILOT_SUBJECTS

    all_files: list[Path] = []

    if subjects_to_scan is None:
        # Scan all subject subdirectories
        all_files = sorted(METADATA_DIR.rglob("*.json"))
    else:
        for subject in subjects_to_scan:
            subject_dir = METADATA_DIR / subject
            if subject_dir.exists():
                all_files.extend(sorted(subject_dir.rglob("*.json")))
            else:
                console.print(f"[yellow]⚠ Subject folder not found: {subject_dir}[/]")

    console.print(f"[dim]📂 Discovered {len(all_files)} data files[/]")
    return sorted(all_files)


def _extract_variant_from_path(path: Path) -> str:
    """
    Extract the variant name by combining the folder name and chunk prefix.

    E.g.  data/Bahasa Indonesia/1/1_chunks_SomeTopic.json → "1_1"
          data/Bahasa Indonesia/1-addon/2_chunks_SomeTopic.json → "1-addon_2"
    """
    parent_name = path.parent.name
    match = re.match(r"^(\d+)_", path.stem)
    chunk_num = match.group(1) if match else "0"
    return f"{parent_name}_{chunk_num}"


def _extract_subject_from_path(path: Path) -> str:
    """
    Extract the subject name from the directory structure.

    E.g.  data/Bahasa Indonesia/1/file.json → "Bahasa Indonesia"
    """
    # The subject is the grandparent of the file (parent of the variant folder)
    return path.parent.parent.name


def load_entry(path: Path) -> dict:
    """
    Load a single game design input JSON file and return an enriched entry dict.

    Adds:
      - 'subject'  : inferred from directory structure
      - 'variant'  : inferred from parent folder name
      - 'source_path': the original Path object (as string)
    """
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object in {path}, got {type(data).__name__}")

    entry = dict(data)  # shallow copy

    # Enrich with path-derived fields
    entry.setdefault("subject", _extract_subject_from_path(path))
    entry.setdefault("variant", _extract_variant_from_path(path))
    entry["source_path"] = str(path)

    # Flatten bacaan fields for easier access downstream
    bacaan = entry.get("bacaan", {})
    if isinstance(bacaan, dict):
        entry["reading_title"] = bacaan.get("judul_utama", "")
        entry["reading_content"] = bacaan.get("konten_markdown", "")
    else:
        entry["reading_title"] = ""
        entry["reading_content"] = ""

    return entry


def _matches_cli_filters(entry: dict, filters: dict) -> bool:
    """
    Apply CLI-level filters.

    Supported filter keys:
      - "subject"    → matches 'mata_pelajaran'
      - "kelas"      → matches 'kelas'
      - "jenjang"    → matches 'jenjang'
      - "difficulty" → matches 'difficulty'
      - "variant"    → matches 'variant'

    All specified filters must match (AND logic).
    Within a single filter, any value may match (OR logic).
    """
    filter_key_map = {
        "subject":    "mata_pelajaran",
        "kelas":      "kelas",
        "jenjang":    "jenjang",
        "difficulty": "difficulty",
        "variant":    "variant",
    }
    for filter_name, entry_key in filter_key_map.items():
        allowed = filters.get(filter_name)
        if allowed:
            entry_val = str(entry.get(entry_key, "")).strip().lower()
            allowed_lower = [str(a).strip().lower() for a in allowed]
            if entry_val not in allowed_lower:
                return False
    return True


def iter_entries(
    *,
    test_mode: bool = False,
    filters: dict | None = None,
) -> Generator[tuple[Path, dict], None, None]:
    """
    Yield (source_path, entry) for every data file that passes all filters.

    Filters applied:
      1. PILOT_SUBJECTS from config (subject-level folder filtering)
      2. CLI filters: --subject, --kelas, --jenjang, --difficulty, --variant

    If test_mode is True, only the first matching entry per subject folder is yielded.
    """
    # Subject-level pre-filter for discover_data_files
    subject_filter: list[str] | None = None
    if filters and "subject" in filters:
        subject_filter = filters["subject"]

    files = discover_data_files(subject_filter=subject_filter)

    seen_subjects: dict[str, int] = {}  # for test mode counting

    for path in files:
        try:
            entry = load_entry(path)
        except (json.JSONDecodeError, ValueError) as exc:
            console.print(f"[yellow]⚠ Skipping {path.name}: {exc}[/]")
            continue

        if filters and not _matches_cli_filters(entry, filters):
            continue

        subject_key = entry.get("mata_pelajaran", entry.get("subject", "unknown"))
        count = seen_subjects.get(subject_key, 0)

        if test_mode and count >= 1:
            continue

        yield path, entry
        seen_subjects[subject_key] = count + 1


def list_available_entries() -> list[dict]:
    """
    Return a list of summary dicts for all available entries (for --list-subjects).
    """
    files = discover_data_files()
    summaries = []
    for path in files:
        try:
            entry = load_entry(path)
            summaries.append({
                "subject":    entry.get("mata_pelajaran", ""),
                "kelas":      entry.get("kelas", ""),
                "jenjang":    entry.get("jenjang", ""),
                "bab_judul":  entry.get("bab_judul", ""),
                "sub_bab":    entry.get("sub_bab", ""),
                "difficulty": entry.get("difficulty", ""),
                "variant":    entry.get("variant", ""),
            })
        except Exception:
            continue
    return summaries
