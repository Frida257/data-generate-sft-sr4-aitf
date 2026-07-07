"""
Configuration — single source of truth for all tunables.

Edit this file to change:
  - which subjects to process
  - which OpenRouter model to use
  - rate-limits, retries, temperature
  - paths to data & prompts
  - which schema file to use for game design generation
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(override=True)

# ── Paths ──────────────────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Where the game design input JSONs live.
# Structure: data/{Subject}/{variant_number}/
# Each file: {n}_chunks_{sub_bab}.json
METADATA_DIR = PROJECT_ROOT / "data"

# Where the prompt/schema files live (loaded at runtime, easy to edit)
PROMPTS_DIR = PROJECT_ROOT / "instruction"

# Where generated game design output is written
OUTPUT_DIR = PROJECT_ROOT / "output"

# ── OpenRouter ─────────────────────────────────────────────────────────
OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1/chat/completions"
# Model, temperature, max_tokens — edit src/models.py to change
# pyrefly: ignore [missing-import]
from src.models import MODEL as OPENROUTER_MODEL  # noqa: E402
# pyrefly: ignore [missing-import]
from src.models import MAX_TOKENS, TEMPERATURE  # noqa: E402

# ── Token Budget ───────────────────────────────────────────────────────
# Target max_seq_length for SFT training (system + user + assistant).
MAX_SEQ_LENGTH: int = 8192

# Tokens reserved for the assistant response (game design JSON can be large).
RESERVED_RESPONSE_TOKENS: int = 3000

# Rough token-to-character ratio for Indonesian text.
CHARS_PER_TOKEN: float = 3.2

# ── Rate-limit & Retry ────────────────────────────────────────────────
MAX_RETRIES: int = 5
RETRY_WAIT_MIN: float = 2.0    # seconds
RETRY_WAIT_MAX: float = 30.0   # seconds
REQUEST_DELAY: float = 1.5     # seconds between requests (be nice to the API)

# ── Schema selection ──────────────────────────────────────────────────
# The game design system prompt is always the same (system_prompt.md).
# Each schema is a separate .md file in PROMPTS_DIR.
# Map schema name → prompt file basename (inside PROMPTS_DIR).
#
# To add a new schema:
#   1. Create a new .md file in instruction/   (e.g. "label_diagram_schema.md")
#   2. Add an entry here:                       "label_diagram": "label_diagram_schema.md"
#   3. Use --schema label_diagram on the CLI.
#
SCHEMA_PROMPT_FILES: dict[str, str] = {
    "match_and_place": "match_and_place_schema.md",
    # Add more schemas here as they become available:
    # "label_diagram":          "label_diagram_schema.md",
     "concept_map_assembler":  "concept_map_assembler_schema.md",
     "comparison_matrix":      "comparison_matrix_schema.md",
     "cause_effect_chain":     "cause_and_effect_chain_schema.md",
     "step_by_step_simulator": "step_by_step_simulator_schema.md",
     "error_correction":       "error_correction_challenge_schema.md",
     "drag_and_build":         "drag_and_build_schema.md",
     "evidence_board":         "evidence_board_schema.md",
}

# Default schema to use when --schema is not provided
DEFAULT_SCHEMA: str = "match_and_place"

# System prompt file (inside PROMPTS_DIR) — same for all schemas
SYSTEM_PROMPT_FILE: str = "system_prompt.md"

# Alternative system prompt that bundles ALL schemas in a single file.
# Used by the "all_schema" pipeline variant:
#   system = system_prompt_all_schema.md   (role + rules + every schema definition)
#   user   = [INPUT] data only             (no [SCHEMA] block needed)
SYSTEM_PROMPT_ALL_SCHEMA_FILE: str = "system_prompt_all_schema.md"

# v2 pipeline: compact system prompt + difficulty-specific user prompt
# Used by the "all_schema_v2" pipeline variant:
#   system = system_prompt_all_schema_v2.md  (compact role + principles + output rules)
#   user   = user_prompt_{low|mid|high}.md   (GAME_TYPE_RULE + schemas for that difficulty)
#             + [INPUT] data block
SYSTEM_PROMPT_ALL_SCHEMA_V2_FILE: str = "system_prompt_all_schema_v2.md"

# Maps difficulty → user prompt file basename (inside PROMPTS_DIR).
USER_PROMPT_FILES_BY_DIFFICULTY: dict[str, str] = {
    "Low":  "user_prompt_low.md",
    "Mid":  "user_prompt_mid.md",
    "High": "user_prompt_high.md",
}

# Prompt versioning — bump when instruction files change
PROMPT_VERSION: str = "v1"
SYSTEM_PROMPT_VERSION: str = "v1"

# ── Difficulty mapping ─────────────────────────────────────────────────
# Maps difficulty values found in the JSON data to canonical names.
# Used for output folder organization.
DIFFICULTY_LEVELS: list[str] = ["Low", "Mid", "High"]

# ── Pilot subjects ───────────────────────────────────────────────────
# Subjects to process. Each entry maps to a top-level folder under METADATA_DIR.
# Set to None to process ALL subjects found in the data directory.
PILOT_SUBJECTS: list[str] | None = [
    "Bahasa Indonesia",
    "IPS",
    "Matematika Umum",
]

# ── Test mode ─────────────────────────────────────────────────────────
# In test mode, only the first entry per subject folder is processed.
TEST_MODE: bool = True
