"""
Prompt builder — loads prompts from disk and builds game design prompts.

Each schema file lives in instruction/<schema_name>_schema.md.
The system prompt is always instruction/system_prompt.md.

The user prompt is assembled as:
  [SCHEMA]
  {schema file content}

  [INPUT]
  atps: {atps}
  reading_reference: {reading_content}
  difficulty: {difficulty}
  subject: {mata_pelajaran}
  class_level: {kelas}
  bab: {bab_judul}
  subbab: {sub_bab}
"""

from __future__ import annotations

import logging
from pathlib import Path

# pyrefly: ignore [missing-import]
from src.config import (
    CHARS_PER_TOKEN,
    DEFAULT_SCHEMA,
    MAX_SEQ_LENGTH,
    PROMPTS_DIR,
    RESERVED_RESPONSE_TOKENS,
    SCHEMA_PROMPT_FILES,
    SYSTEM_PROMPT_FILE,
    SYSTEM_PROMPT_ALL_SCHEMA_FILE,
    SYSTEM_PROMPT_ALL_SCHEMA_V2_FILE,
    USER_PROMPT_FILES_BY_DIFFICULTY,
)

log = logging.getLogger(__name__)


def _read(filename: str) -> str:
    """Read a prompt file from PROMPTS_DIR, strip trailing whitespace."""
    path = PROMPTS_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Prompt file not found: {path}")
    return path.read_text(encoding="utf-8").strip()


def load_system_prompt() -> str:
    """Return the full system prompt text."""
    return _read(SYSTEM_PROMPT_FILE)


def load_all_schema_system_prompt() -> str:
    """
    Return the combined system prompt that includes ALL schema definitions.

    Used by the ``all_schema`` pipeline where:
      - system = system_prompt_all_schema.md  (role + rules + every schema)
      - user   = [INPUT] data only
    """
    return _read(SYSTEM_PROMPT_ALL_SCHEMA_FILE)


def load_all_schema_v2_system_prompt() -> str:
    """
    Return the compact v2 system prompt (system_prompt_all_schema_v2.md).

    Used by the ``all_schema_v2`` pipeline where:
      - system = system_prompt_all_schema_v2.md  (role + design principles + output rules)
      - user   = user_prompt_{low|mid|high}.md + [INPUT] data block
    """
    return _read(SYSTEM_PROMPT_ALL_SCHEMA_V2_FILE)


def load_schema_prompt(schema: str) -> str:
    """
    Return the schema instruction text for the given schema name.

    Parameters
    ----------
    schema : str
        Schema name key (e.g. "matching_pairs"). Must be registered in
        SCHEMA_PROMPT_FILES in src/config.py.

    Raises
    ------
    ValueError
        If the schema key is not found in SCHEMA_PROMPT_FILES.
    FileNotFoundError
        If the schema file does not exist on disk.
    """
    filename = SCHEMA_PROMPT_FILES.get(schema)
    if not filename:
        available = ", ".join(SCHEMA_PROMPT_FILES.keys())
        raise ValueError(
            f"Unknown schema: '{schema}'. "
            f"Available schemas: {available}. "
            f"Register new schemas in src/config.py → SCHEMA_PROMPT_FILES."
        )
    return _read(filename)


def list_available_schemas() -> list[str]:
    """Return all registered schema names."""
    return list(SCHEMA_PROMPT_FILES.keys())


# ── Token Budget ──────────────────────────────────────────────────────

def _estimate_tokens(text: str) -> int:
    """Estimate token count from character length using CHARS_PER_TOKEN ratio."""
    return int(len(text) / CHARS_PER_TOKEN)


def _truncate_reading_to_budget(
    reading_content: str,
    fixed_chars: int,
    sub_bab: str = "",
) -> str:
    """
    Truncate reading_content so the total sample fits within MAX_SEQ_LENGTH.

    Token budget breakdown:
      MAX_SEQ_LENGTH = system_prompt + user_prompt + assistant_response
                     = fixed_parts + reading_content + RESERVED_RESPONSE_TOKENS

    If reading_content fits within the remaining budget, it is returned unchanged.
    If it exceeds the budget, it is truncated at the last sentence boundary.
    """
    if not reading_content:
        return reading_content

    fixed_tokens = int(fixed_chars / CHARS_PER_TOKEN)
    remaining_tokens = MAX_SEQ_LENGTH - RESERVED_RESPONSE_TOKENS - fixed_tokens

    if remaining_tokens <= 0:
        log.warning(
            "[TokenBudget] No room for reading content in '%s'. "
            "Fixed parts already use %d tokens (budget: %d - %d reserved).",
            sub_bab, fixed_tokens, MAX_SEQ_LENGTH, RESERVED_RESPONSE_TOKENS,
        )
        return ""

    max_chars = int(remaining_tokens * CHARS_PER_TOKEN)

    if len(reading_content) <= max_chars:
        return reading_content

    truncated = reading_content[:max_chars]
    last_period = truncated.rfind(". ")
    if last_period > max_chars * 0.5:
        truncated = truncated[: last_period + 1]

    original_tok = _estimate_tokens(reading_content)
    truncated_tok = _estimate_tokens(truncated)
    log.warning(
        "[TokenBudget] Truncated reading content for '%s': %d → %d tokens "
        "(--%d tok, budget: %d tok)",
        sub_bab, original_tok, truncated_tok,
        original_tok - truncated_tok, remaining_tokens,
    )

    return truncated + "\n[TRUNCATED]"


# ── Prompt Assembly ───────────────────────────────────────────────────

def build_user_prompt(
    entry: dict,
    schema: str = DEFAULT_SCHEMA,
) -> str:
    """
    Build a complete user prompt for a game design generation request.

    Structure:
      [SCHEMA]
      {schema file content}

      [INPUT]
      atps: ...
      reading_reference: ...
      difficulty: ...
      subject: ...
      class_level: ...
      bab: ...
      subbab: ...

    Parameters
    ----------
    entry : dict
        A single loaded entry from metadata_loader.load_entry().
        Must contain: mata_pelajaran, kelas, jenjang, bab_judul, sub_bab,
                      difficulty, reading_content, atps.
    schema : str
        Schema name key. Must be registered in SCHEMA_PROMPT_FILES.
    """
    schema_text = load_schema_prompt(schema)
    system_prompt_text = load_system_prompt()

    # ── Extract fields ──
    mata_pelajaran = entry.get("mata_pelajaran", "")
    kelas          = entry.get("kelas", "")
    bab_judul      = entry.get("bab_judul", "")
    sub_bab        = entry.get("sub_bab", "")
    difficulty     = entry.get("difficulty", "")
    atps           = entry.get("atps", "").strip()
    reading_title   = entry.get("reading_title", "")
    reading_content = entry.get("reading_content", "")

    # ── Token budget: truncate reading content if needed ──
    # Fixed chars = system prompt + schema text + all other input fields
    input_header = (
        f"[SCHEMA]\n{schema_text}\n\n"
        f"[INPUT]\n"
        f"atps: {atps}\n"
        f"difficulty: {difficulty}\n"
        f"subject: {mata_pelajaran}\n"
        f"class_level: {kelas}\n"
        f"bab: {bab_judul}\n"
        f"subbab: {sub_bab}\n"
        f"reading_title: {reading_title}\n"
        f"reading_reference:\n"
    )
    fixed_chars = len(system_prompt_text) + len(input_header)

    reading_content = _truncate_reading_to_budget(
        reading_content,
        fixed_chars,
        sub_bab=sub_bab,
    )

    # ── Assemble full user prompt ──
    user_prompt = (
        f"[SCHEMA]\n{schema_text}\n\n"
        f"[INPUT]\n"
        f"atps: {atps}\n"
        f"difficulty: {difficulty}\n"
        f"subject: {mata_pelajaran}\n"
        f"class_level: {kelas}\n"
        f"bab: {bab_judul}\n"
        f"subbab: {sub_bab}\n"
        f"reading_title: {reading_title}\n"
        f"reading_reference:\n{reading_content}"
    )

    return user_prompt


def build_user_prompt_data_only(entry: dict) -> str:
    """
    Build a data-only user prompt for the ``all_schema`` pipeline.

    In this pipeline the system prompt (system_prompt_all_schema.md) already
    contains the role, game-type rules, design principles, steps, strict-output
    rules, self-validation checklist, AND every schema definition.  The user
    prompt therefore only needs to supply the raw input data.

    Structure::

        [INPUT]
        atps: ...
        difficulty: ...
        subject: ...
        class_level: ...
        bab: ...
        subbab: ...
        reading_title: ...
        reading_reference:
        {reading_content}

    Parameters
    ----------
    entry : dict
        A single loaded entry from metadata_loader.load_entry().
        Must contain: mata_pelajaran, kelas, bab_judul, sub_bab,
                      difficulty, reading_content, atps.
    """
    system_prompt_text = load_all_schema_system_prompt()

    # ── Extract fields ──
    mata_pelajaran  = entry.get("mata_pelajaran", "")
    kelas           = entry.get("kelas", "")
    bab_judul       = entry.get("bab_judul", "")
    sub_bab         = entry.get("sub_bab", "")
    difficulty      = entry.get("difficulty", "")
    atps            = entry.get("atps", "").strip()
    reading_title   = entry.get("reading_title", "")
    reading_content = entry.get("reading_content", "")

    # ── Token budget: truncate reading content if needed ──
    input_header = (
        f"[INPUT]\n"
        f"atps: {atps}\n"
        f"difficulty: {difficulty}\n"
        f"subject: {mata_pelajaran}\n"
        f"class_level: {kelas}\n"
        f"bab: {bab_judul}\n"
        f"subbab: {sub_bab}\n"
        f"reading_title: {reading_title}\n"
        f"reading_reference:\n"
    )
    fixed_chars = len(system_prompt_text) + len(input_header)

    reading_content = _truncate_reading_to_budget(
        reading_content,
        fixed_chars,
        sub_bab=sub_bab,
    )

    # ── Assemble full user prompt (data only, no [SCHEMA] block) ──
    user_prompt = (
        f"[INPUT]\n"
        f"atps: {atps}\n"
        f"difficulty: {difficulty}\n"
        f"subject: {mata_pelajaran}\n"
        f"class_level: {kelas}\n"
        f"bab: {bab_judul}\n"
        f"subbab: {sub_bab}\n"
        f"reading_title: {reading_title}\n"
        f"reading_reference:\n{reading_content}"
    )

    return user_prompt


def build_user_prompt_v2(entry: dict) -> str:
    """
    Build a user prompt for the ``all_schema_v2`` pipeline.

    Structure::

        {difficulty-specific user prompt content}

        [INPUT]
        atps: ...
        difficulty: ...
        subject: ...
        class_level: ...
        bab: ...
        subbab: ...
        reading_title: ...
        reading_reference:
        {reading_content}

    The difficulty-specific block comes from:
      - ``user_prompt_low.md``  for difficulty == "Low"
      - ``user_prompt_mid.md``  for difficulty == "Mid"
      - ``user_prompt_high.md`` for difficulty == "High"

    Parameters
    ----------
    entry : dict
        A single loaded entry from metadata_loader.load_entry().
        Must contain: mata_pelajaran, kelas, bab_judul, sub_bab,
                      difficulty, reading_content, atps.

    Raises
    ------
    ValueError
        If difficulty is not one of Low / Mid / High.
    """
    system_prompt_text = load_all_schema_v2_system_prompt()

    # ── Extract fields ──
    mata_pelajaran  = entry.get("mata_pelajaran", "")
    kelas           = entry.get("kelas", "")
    bab_judul       = entry.get("bab_judul", "")
    sub_bab         = entry.get("sub_bab", "")
    difficulty      = entry.get("difficulty", "")
    atps            = entry.get("atps", "").strip()
    reading_title   = entry.get("reading_title", "")
    reading_content = entry.get("reading_content", "")

    # ── Load difficulty-specific user prompt prefix ──
    diff_file = USER_PROMPT_FILES_BY_DIFFICULTY.get(difficulty)
    if not diff_file:
        available = ", ".join(USER_PROMPT_FILES_BY_DIFFICULTY.keys())
        raise ValueError(
            f"Unknown difficulty '{difficulty}' for v2 pipeline. "
            f"Expected one of: {available}."
        )
    diff_prompt_text = _read(diff_file)

    # ── Token budget: truncate reading content if needed ──
    # Fixed chars = system prompt + difficulty prompt prefix + input header
    input_header = (
        f"\n\n[INPUT]\n"
        f"atps: {atps}\n"
        f"difficulty: {difficulty}\n"
        f"subject: {mata_pelajaran}\n"
        f"class_level: {kelas}\n"
        f"bab: {bab_judul}\n"
        f"subbab: {sub_bab}\n"
        f"reading_title: {reading_title}\n"
        f"reading_reference:\n"
    )
    fixed_chars = len(system_prompt_text) + len(diff_prompt_text) + len(input_header)

    reading_content = _truncate_reading_to_budget(
        reading_content,
        fixed_chars,
        sub_bab=sub_bab,
    )

    # ── Assemble full user prompt ──
    user_prompt = (
        f"{diff_prompt_text}"
        f"\n\n[INPUT]\n"
        f"atps: {atps}\n"
        f"difficulty: {difficulty}\n"
        f"subject: {mata_pelajaran}\n"
        f"class_level: {kelas}\n"
        f"bab: {bab_judul}\n"
        f"subbab: {sub_bab}\n"
        f"reading_title: {reading_title}\n"
        f"reading_reference:\n{reading_content}"
    )

    return user_prompt
