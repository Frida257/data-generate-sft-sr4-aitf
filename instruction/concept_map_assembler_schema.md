[TASK]
Generate EXACTLY a content for concept map assembler game in JSON format.

[OUTPUT_SCHEMA]
[
{
"game_type": "concept_map_assembler",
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
"nodes": [
{"id": "{{node_id_1}}", "label": "{{node_label_1}}", "type": "concept"},
{"id": "{{node_id_2}}", "label": "{{node_label_2}}", "type": "concept"},
{"id": "{{node_id_3}}", "label": "{{node_label_3}}", "type": "concept"}
],
"correct_edges": [
{"id": "{{edge_id_1}}", "from": "{{node_id_source_1}}", "to": "{{node_id_target_1}}", "label": "{{edge_label_1}}", "explanation": "{{explanation_1}}"},
{"id": "{{edge_id_2}}", "from": "{{node_id_source_2}}", "to": "{{node_id_target_2}}", "label": "{{edge_label_2}}", "explanation": "{{explanation_2}}"}
],
"edge_label_distractors": [
{"label": "{{distractor_edge_label_1}}", "explanation": "{{explanation_distractor_1}}"},
{"label": "{{distractor_edge_label_2}}", "explanation": "{{explanation_distractor_2}}"}
]
}
}
}
]

[PAYLOAD_RULES]

1. All node IDs referenced in correct_edges (from/to) must exist in the nodes array.
2. Each edge must have a directional label describing the relationship (e.g. "menyebabkan", "menghasilkan", "terdiri dari").
3. edge_label_distractors are plausible but incorrect relationship labels drawn from the same domain.
4. All explanation must explain why the edge is correctly/wrongly connected to the nodes.
5. No self-loops allowed (from and to must be different node IDs).
6. No duplicate edges (same from-to pair must not appear more than once).
7. Item content types must be valid (text|latex). If it contains latex or math, use $$ before and after.
8. All item in the same game must differ from each other and differ from distractors. Do not give the same value to items or distractors.
9. All string values must be properly JSON escaped (\n \\ \" \').
10. Total nodes >= 3; Maximum total nodes = 6.
11. Total correct_edges >= 2; Maximum total correct_edges = 8.
12. Total edge_label_distractors >= 0; Maximum = 2.
13. CRITICAL — Total nodes MUST be between 3 and 6. Do NOT create 7, 8, or 10 nodes. If the concept has many sub-concepts, group them into max 6 nodes.
14. CRITICAL — No self-loops (from == to) and no duplicate edges (same from-to pair). Every edge MUST have a non-empty `label` field.
15. CRITICAL — Every edge_label_distractor MUST have a non-empty `explanation` field.

[VALIDATION_CHECKLIST]

BEFORE outputting, verify each of these. If ANY fails, fix the JSON:
- Total nodes is between 3 and 6? (NOT 7, NOT 8, NOT 10)
- Total correct_edges is between 2 and 8?
- No edge has from == to (self-loop)?
- No two edges share the same (from, to) pair?
- Every edge has a non-empty `label`?
- Every edge_label_distractor has `explanation`?

[COMMON_MISTAKES]

DO NOT make these errors:
- Creating 7-10 nodes. Maximum is 6. Merge related sub-concepts if needed.
- Creating self-loops where a node connects to itself.
- Creating duplicate edges between the same two nodes.
