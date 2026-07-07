[TASK]
Generate EXACTLY a content for comparison matrix game in JSON format.

[OUTPUT_SCHEMA]
[
{
"game_type": "comparison_matrix",
"game": {
"title": "{{title}}",
"story": "{{story}}",
"visual_theme": "{{visual_theme}}",
"win_message": "{{win_message}}",
"win_logic": "{{win_logic}}",
"lose_message": "{{lose_message}}",
"lose_logic": "{{lose_logic}}",
"payload": {
"text_size": "{{text_size}}",
"template_description": "{{template_description}}",
"rows": [
{"id": "{{row_id_1}}", "label": "{{row_label_1}}"},
{"id": "{{row_id_2}}", "label": "{{row_label_2}}"}
],
"columns": [
{"id": "{{col_id_1}}", "label": "{{col_label_1}}"},
{"id": "{{col_id_2}}", "label": "{{col_label_2}}"}
],
"descriptor_tiles": [
{"id": "{{tile_id_1}}", "content": {"type": "{{tile_type_1}}", "content": "{{tile_content_1}}"}, "target_row": "{{row_id}}", "target_col": "{{col_id}}", "explanation": "{{explanation_1}}"},
{"id": "{{tile_id_2}}", "content": {"type": "{{tile_type_2}}", "content": "{{tile_content_2}}"}, "target_row": "{{row_id}}", "target_col": "{{col_id}}", "explanation": "{{explanation_2}}"},
{"id": "{{tile_id_3}}", "content": {"type": "{{tile_type_3}}", "content": "{{tile_content_3}}"}, "target_row": "{{row_id}}", "target_col": "{{col_id}}", "explanation": "{{explanation_3}}"}
],
"tile_distractors": [
{"id": "{{distractor_id_1}}", "type": "{{distractor_type_1}}", "content": "{{distractor_content_1}}", "explanation": "{{explanation_distractor_1}}"},
{"id": "{{distractor_id_2}}", "type": "{{distractor_type_2}}", "content": "{{distractor_content_2}}", "explanation": "{{explanation_distractor_2}}"}
]
}
}
}
]

[PAYLOAD_RULES]

1. Each descriptor_tile must have a valid target_row matching an existing row ID and a valid target_col matching an existing column ID.
2. Each (target_row, target_col) cell pair must be unique across all descriptor_tiles — one tile per cell.
3. Total tiles must equal total rows × total columns (grid must be fully fillable).
4. Distractors must use different IDs from descriptor_tiles, rows, and columns.
5. Item content types must be valid (text|latex). If it contains latex or math, use $$ before and after.
6. All explanation must explain why the tile is correctly/wrongly matched with the rows and columns.
7. All item in the same game must differ from each other and differ from distractors. Do not give the same value to items or distractors.
8. All string values must be properly JSON escaped (\n \\ \" \').
9. Total rows >= 2; Maximum total rows = 3.
10. Total columns >= 2; Maximum total columns = 3.
11. Total tiles must >= 4 and <= 9.
12. Total tile_distractors >= 0; Maximum = 2.
13. CRITICAL — Every tile_distractor MUST have a non-empty `explanation` field. A distractor without explanation is INVALID.
14. CRITICAL — Each tile maps to one CELL (row × column intersection), NOT one row. With 2 rows and 3 columns, you need EXACTLY 6 tiles. With 3 rows and 3 columns, you need EXACTLY 9 tiles. Each (target_row, target_col) pair must be UNIQUE — no two tiles may share the same cell.

[VALIDATION_CHECKLIST]

BEFORE outputting, verify each of these. If ANY fails, fix the JSON:
- rows count is 2 or 3? (NOT 4, NOT 5)
- columns count is 2 or 3? (NOT 4, NOT 5)
- total descriptor_tiles == rows × columns? (e.g. 2×3=6 tiles, 3×3=9 tiles)
- Every (target_row, target_col) pair is unique across all tiles?
- Every target_row references a valid row ID from the rows array?
- Every target_col references a valid column ID from the columns array?
- Every tile_distractor has a non-empty `explanation`?

[COMMON_MISTAKES]

DO NOT make these errors:
- Creating one tile per row instead of one tile per cell. 2 rows × 2 columns = 4 tiles, NOT 2.
- Creating duplicate (target_row, target_col) pairs. Each cell can only have ONE tile.
- Creating 4+ rows or 4+ columns. Maximum is 3 for each.
- Having more tiles than cells (e.g. 8 tiles for a 2×2 grid that only has 4 cells).
- Omitting the `explanation` field from tile_distractors.
