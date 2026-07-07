# Game Design Generator

Generate educational game designs in JSON format from curriculum data using the OpenRouter API.

The system reads per-subbab input JSONs (with difficulty, ATPs, and reading references), sends them to an LLM with a system prompt and a game-design schema, and saves the resulting game design JSON.

## Quick Start

```bash
# 1. Install dependencies
uv sync

# 2. Add your API key
#    Edit .env — your OPENROUTER_API_KEY is already configured

# 3. Choose your model
#    Edit src/models.py to select which OpenRouter model to use

# 4. Preview what will be generated (no API calls)
uv run main.py --dry-run

# 5. Run in test mode (1 entry per subject — fast & cheap)
uv run main.py --test

# 6. Full production run
uv run main.py
```

## CLI Reference

| Flag                   | Description                                                                    |
| ---------------------- | ------------------------------------------------------------------------------ |
| `--schema <name>`      | Schema(s) to use. Repeatable. Default: `matching_pairs`. See `--list-schemas`. |
| `--subject <name>`     | Filter by `mata_pelajaran`. Repeatable.                                        |
| `--kelas <name>`       | Filter by `kelas`. Repeatable.                                                 |
| `--jenjang <name>`     | Filter by `jenjang`. Repeatable.                                               |
| `--difficulty <level>` | Filter by difficulty: `Low`, `Mid`, or `High`. Repeatable.                     |
| `--variant <n>`        | Filter by chunk variant folder number (e.g. `1`, `2`, `3`). Repeatable.        |
| `--test`               | Test mode — only 1 entry per subject                                           |
| `--dry-run`            | Preview the generation plan without API calls                                  |
| `--list-subjects`      | List all available data entries and exit                                       |
| `--list-schemas`       | List all registered schema names and exit                                      |
| `--fail-fast-network`  | Stop early when OpenRouter is unreachable after retries                        |

### Examples

```bash
# Run with the default schema (matching_pairs)
uv run main.py

# Run a specific schema
uv run main.py --schema matching_pairs

# Run multiple schemas in one pass
uv run main.py --schema matching_pairs --schema label_diagram

# Only process Low-difficulty entries
uv run main.py --difficulty Low

# Filter by subject
uv run main.py --subject "Bahasa Indonesia"

# Filter by subject + difficulty
uv run main.py --subject IPS --difficulty Mid

# Filter by variant folder
uv run main.py --variant 1

# Test mode — 1 entry per subject only
uv run main.py --test

# Preview what would run
uv run main.py --dry-run

# List all available data entries
uv run main.py --list-subjects

# List all registered schemas
uv run main.py --list-schemas
```

## Project Structure

```
├── .env                     # ← Your OpenRouter API key (gitignored)
├── .python-version          # Target Python version specification
├── pyproject.toml           # Project configuration & dependencies list
├── uv.lock                  # Lockfile managed by uv for reproducibility
├── main.py                  # CLI entry point
├── src/
│   ├── config.py            # Paths, schema registry, pilot subjects, rate-limits
│   ├── models.py            # ← Model selection (edit this!)
│   ├── client.py            # OpenRouter HTTP client + retry logic
│   ├── prompt_builder.py    # Loads system_prompt + schema, builds user prompt
│   ├── metadata_loader.py   # Discovers & loads input JSON files
│   └── pipeline.py          # Orchestration engine
├── instruction/             # Prompt files (edit these!)
│   ├── system_prompt.md     # ← Main system prompt (same for ALL schemas)
│   └── matching_pairs_schema.md   # Schema instruction for matching_pairs game type
│   # Add more schema files here as needed
├── notebooks/               # Jupyter notebooks for vocabulary/token experiments
│   └── token_count_qwen35_9b_base.ipynb
├── data/                    # Input data (one JSON per sub_bab)
│   ├── Bahasa Indonesia/
│   │   ├── 1/   ← variant folder
│   │   │   └── 1_chunks_{sub_bab}.json
│   │   ├── 2/
│   │   └── 3/
│   ├── IPS/
│   │   ├── 1/
│   │   ├── 2/
│   │   └── 3/
│   └── Matematika Umum/
│       ├── 1/
│       ├── 2/
│       └── 3/
└── output/                  # Generated game designs (auto-created)
    └── {Subject}/
        └── {difficulty}/
            └── {subbab}_{game_type}.json

```

## Key Config Files

| File                             | What to edit                                              |
| -------------------------------- | --------------------------------------------------------- |
| `.env`                           | `OPENROUTER_API_KEY`                                      |
| `src/models.py`                  | Model name, temperature, max_tokens                       |
| `src/config.py`                  | Schema registry, pilot subjects, rate-limits, paths       |
| `instruction/system_prompt.md`   | Main game designer system prompt (all schemas share this) |
| `instruction/<schema>_schema.md` | Per-schema task instructions & output schema              |

## How It Works

1. **Data** is read from `data/{Subject}/{variant}/` — each `.json` file is a single flat object with:
   - `jenjang`, `kelas`, `mata_pelajaran`, `bab_judul`, `sub_bab`
   - `difficulty` — `"Low"` / `"Mid"` / `"High"`
   - `bacaan` — `{ "judul_utama": "...", "konten_markdown": "..." }` (reading reference)
   - `atps` — learning objective string

2. **System prompt** (`instruction/system_prompt.md`) defines the game designer role, game type selection rules by difficulty, and strict JSON output rules. It is **the same for all schemas**.

3. **Schema prompt** (`instruction/<schema>_schema.md`) provides the per-schema `[TASK]`, `[OUTPUT_SCHEMA]`, and `[PAYLOAD_RULES]` sections. Chosen at runtime via `--schema`.

4. **User prompt** is assembled as:

   ```
   [SCHEMA]
   {schema file content}

   [INPUT]
   atps: ...
   difficulty: ...
   subject: ...
   class_level: ...
   bab: ...
   subbab: ...
   reading_title: ...
   reading_reference:
   {reading content}
   ```

5. Output is one JSON file per input file:

   ```
   output/{Subject}/{difficulty}/{subbab}_{game_type}.json
   ```

   Re-running skips existing files (resume-safe).

6. **Token budget**: If the total estimated tokens exceed `MAX_SEQ_LENGTH` (8192), the pipeline retries with a compressed reading content (60% budget + concise instruction). Saves with a `budget_exceeded` flag if still over.

## Output Format

Each output file is a JSON record:

```json
{
  "system": "<system prompt text>",
  "user":   "<user prompt text>",
  "assistant": { ... },
  "metadata": {
    "id": "uuid",
    "provider": "openrouter",
    "model": "google/gemini-2.5-flash-lite",
    "created_at": "2026-06-10T...",
    "schema": "matching_pairs",
    "jenjang": "SMA",
    "kelas": "Kelas 10",
    "mata_pelajaran": "Bahasa Indonesia",
    "bab_judul": "...",
    "sub_bab": "...",
    "difficulty": "Low",
    "variant": "1",
    "source_file": "1_chunks_Membandingkan_Informasi....json",
    "est_tokens": {
      "system": 512,
      "user": 1024,
      "assistant": 800,
      "total": 2336,
      "max_seq_length": 8192,
      "exceeds_budget": false
    },
    "quality_flags": {
      "valid_json": true,
      "contains_markdown_leak": false
    }
  }
}
```

## Adding a New Schema

1. Create a new instruction file in `instruction/`, e.g. `label_diagram_schema.md`
   - Follow the same structure as `matching_pairs_schema.md`:
     `[TASK]`, `[OUTPUT_SCHEMA]`, `[PAYLOAD_RULES]`, `[STRICT_OUTPUT_RULES]`

2. Register it in `src/config.py` → `SCHEMA_PROMPT_FILES`:

   ```python
   SCHEMA_PROMPT_FILES: dict[str, str] = {
       "matching_pairs":  "matching_pairs_schema.md",
       "label_diagram":   "label_diagram_schema.md",   # ← add here
   }
   ```

3. Run with `--schema label_diagram`:
   ```bash
   uv run main.py --schema label_diagram
   uv run main.py --schema label_diagram --difficulty Low
   ```

## Assignment Commands (Auto-Routed)

To run the generator using the dynamic schema router (which maps each sub-chapter to its most appropriate natural game design format):

### Bahasa Indonesia (936 runs total)

```bash
# Low difficulty (312 entries) -> match_and_place
uv run main.py --auto-route --subject "Bahasa Indonesia" --difficulty Low

# Mid difficulty (312 entries) -> dynamic Mid schemas
uv run main.py --auto-route --subject "Bahasa Indonesia" --difficulty Mid

# High difficulty (312 entries) -> dynamic High schemas
uv run main.py --auto-route --subject "Bahasa Indonesia" --difficulty High
```

### IPS (621 runs total)

```bash
# Low difficulty (207 entries) -> match_and_place
uv run main.py --auto-route --subject "IPS" --difficulty Low

# Mid difficulty (207 entries) -> dynamic Mid schemas
uv run main.py --auto-route --subject "IPS" --difficulty Mid

# High difficulty (207 entries) -> dynamic High schemas
uv run main.py --auto-route --subject "IPS" --difficulty High
```

### Matematika Umum (342 runs total)

```bash
# Low difficulty (114 entries) -> match_and_place
uv run main.py --auto-route --subject "Matematika Umum" --difficulty Low

# Mid difficulty (114 entries) -> dynamic Mid schemas
uv run main.py --auto-route --subject "Matematika Umum" --difficulty Mid

# High difficulty (114 entries) -> dynamic High schemas
uv run main.py --auto-route --subject "Matematika Umum" --difficulty High
```

## Collaborative Strategy: Option B (15K Dataset Goal)

To achieve the **15,192 dataset items** target, the work is split among **three people** by subject. Each person will perform **3 loops** of generation, changing the `TEMPERATURE` configuration in [models.py](file:///d:/UNIV/belajar%20ai/aitf_fase4/data_prep_for_sft_v3/src/models.py) for each loop and renaming the output folder to prevent overwriting.

### Setup for Each Loop

1. Open [src/models.py](file:///d:/UNIV/belajar%20ai/aitf_fase4/data_prep_for_sft_v3/src/models.py) and change `TEMPERATURE` to the value specified for the loop.
2. Run the commands for your assigned subject.
3. Once the loop finishes, rename the `output` directory in your project root to `output_temp_<val>` (e.g. `output_temp_0.3`) before starting the next loop.

---

### 👤 Person 1: Bahasa Indonesia (7,488 items total)

- **Loop 1 (Temp = 0.3):** Set temperature to `0.3`, run these commands, then rename `output` to `output_temp_0.3`
- **Loop 2 (Temp = 0.7):** Set temperature to `0.7`, run these commands, then rename `output` to `output_temp_0.7`
- **Loop 3 (Temp = 1.1):** Set temperature to `1.1`, run these commands, then rename `output` to `output_temp_1.1`

```bash
# Low Difficulty (312 items per loop)
uv run main.py --subject "Bahasa Indonesia" --difficulty Low --schema match_and_place

# Mid Difficulty (936 items per loop)
uv run main.py --subject "Bahasa Indonesia" --difficulty Mid --schema concept_map_assembler --schema comparison_matrix --schema cause_effect_chain

# High Difficulty (1,248 items per loop)
uv run main.py --subject "Bahasa Indonesia" --difficulty High --schema step_by_step_simulator --schema error_correction --schema drag_and_build --schema evidence_board
```

---

### 👤 Person 2: IPS (4,968 items total)

- **Loop 1 (Temp = 0.3):** Set temperature to `0.3`, run these commands, then rename `output` to `output_temp_0.3`
- **Loop 2 (Temp = 0.7):** Set temperature to `0.7`, run these commands, then rename `output` to `output_temp_0.7`
- **Loop 3 (Temp = 1.1):** Set temperature to `1.1`, run these commands, then rename `output` to `output_temp_1.1`

```bash
# Low Difficulty (207 items per loop)
uv run main.py --subject "IPS" --difficulty Low --schema match_and_place

# Mid Difficulty (621 items per loop)
uv run main.py --subject "IPS" --difficulty Mid --schema concept_map_assembler --schema comparison_matrix --schema cause_effect_chain

# High Difficulty (828 items per loop)
uv run main.py --subject "IPS" --difficulty High --schema step_by_step_simulator --schema error_correction --schema drag_and_build --schema evidence_board
```

---

### 👤 Person 3: Matematika Umum (2,736 items total)

- **Loop 1 (Temp = 0.3):** Set temperature to `0.3`, run these commands, then rename `output` to `output_temp_0.3`
- **Loop 2 (Temp = 0.7):** Set temperature to `0.7`, run these commands, then rename `output` to `output_temp_0.7`
- **Loop 3 (Temp = 1.1):** Set temperature to `1.1`, run these commands, then rename `output` to `output_temp_1.1`

```bash
# Low Difficulty (114 items per loop)
uv run main.py --subject "Matematika Umum" --difficulty Low --schema match_and_place

# Mid Difficulty (342 items per loop)
uv run main.py --subject "Matematika Umum" --difficulty Mid --schema concept_map_assembler --schema comparison_matrix --schema cause_effect_chain

# High Difficulty (456 items per loop)
uv run main.py --subject "Matematika Umum" --difficulty High --schema step_by_step_simulator --schema error_correction --schema drag_and_build --schema evidence_board
```

---

> **Note:** If some entries fail, re-running the same command is safe — already-generated files are skipped automatically.
>
> **Tip:** If you see network errors (`getaddrinfo failed`, `network unreachable`, or timeout), add `--fail-fast-network` so the pipeline stops quickly and can be resumed when the connection is restored.
