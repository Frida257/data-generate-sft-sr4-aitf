[TASK]
Generate EXACTLY a content for error correction challenge game in JSON format.

[OUTPUT_SCHEMA]
[
{
"game_type": "error_correction_challenge",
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
"worked_solution": [
{"id": "{{element_id_1}}", "content": {"type": "{{element_type_1}}", "content": "{{element_content_1}}"}, "is_error": false},
{"id": "{{element_id_2}}", "content": {"type": "{{element_type_2}}", "content": "{{element_content_2}}"}, "is_error": true, "correction_target": "{{correction_tile_id}}"},
{"id": "{{element_id_3}}", "content": {"type": "{{element_type_3}}", "content": "{{element_content_3}}"}, "is_error": false},
{"id": "{{element_id_4}}", "content": {"type": "{{element_type_4}}", "content": "{{element_content_4}}"}, "is_error": true, "correction_target": "{{correction_tile_id_2}}"}
],
"correction_bank": [
{"id": "{{correction_tile_id}}", "content": {"type": "{{correction_type_1}}", "content": "{{correction_content_1}}"}, "explanation": "{{explanation_1}}"},
{"id": "{{correction_tile_id_2}}", "content": {"type": "{{correction_type_2}}", "content": "{{correction_content_2}}"}, "explanation": "{{explanation_2}}"}
],
"correction_distractors": [
{"id": "{{distractor_id_1}}", "type": "{{distractor_type_1}}", "content": "{{distractor_content_1}}", "explanation": "{{explanation_distractor_1}}"},
{"id": "{{distractor_id_2}}", "type": "{{distractor_type_2}}", "content": "{{distractor_content_2}}", "explanation": "{{explanation_distractor_2}}"}
]
}
}
}
]

[PAYLOAD_RULES]

1. Elements with is_error: true must include a correction_target that matches a valid ID in correction_bank.
2. Elements with is_error: false must NOT include a correction_target field.
3. Each correction_target in errored elements must map to exactly one tile in correction_bank.
4. correction_distractors are plausible but incorrect correction tiles that do not fix any error.
5. Distractors must use different IDs from worked_solution elements and correction_bank.
6. Item content types must be valid (text|latex). If it contains latex or math, use $$ before and after.
7. All explanation must explain why the tile is correctly/wrongly matched with the rows and columns.
8. All item in the same game must differ from each other and differ from distractors. Do not give the same value to items or distractors.
9. All string values must be properly JSON escaped (\n \\ \" \').
10. Total worked_solution elements >= 4; Maximum = 8.
11. Total errors (is_error: true) = worked_solution-2;
12. Total correction_bank tiles = Total errors.
13. Total correction_distractors >= 0; Maximum = 2.
14. CRITICAL — Every correction_distractor MUST have a non-empty `explanation` field. A distractor without explanation is INVALID.
15. CRITICAL — Count your worked_solution elements carefully. The total MUST be between 4 and 8. Do NOT exceed 8 elements.
16. CRITICAL — Verify: number of elements with `is_error: true` must equal worked_solution length - 2. And correction_bank length must equal the number of errors. If worked_solution has 6 elements, exactly 4 must have is_error: true, and correction_bank must have exactly 4 tiles.

[VALIDATION_CHECKLIST]

BEFORE outputting, verify each of these. If ANY fails, fix the JSON:
- worked_solution has 4-8 elements? (NOT 9, NOT 10, NOT 15)
- Number of is_error:true elements == worked_solution length - 2?
- correction_bank length == number of is_error:true elements?
- Every correction_distractor has a non-empty `explanation`?
- Every errored element's correction_target matches a correction_bank tile ID?

[COMMON_MISTAKES]

DO NOT make these errors:
- Creating 10+ worked_solution elements. Maximum is 8.
- Having correction_bank tiles that don't match any error. correction_bank count must equal error count.
- Omitting the `explanation` field from correction_distractors.
- Having 0 errors when correction_bank has tiles (mismatch).
