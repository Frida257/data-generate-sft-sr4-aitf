[TASK]
Generate EXACTLY a content for cause-and-effect chain game in JSON format.

[OUTPUT_SCHEMA]
[
{
"game_type": "cause_and_effect_chain",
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
"chain_nodes": [
{"id": "{{node_id_1}}", "content": {"type": "{{node_type_1}}", "content": "{{node_content_1}}"}, "correct_order": 1, "explanation": "{{explanation_1}}"},
{"id": "{{node_id_2}}", "content": {"type": "{{node_type_2}}", "content": "{{node_content_2}}"}, "correct_order": 2, "explanation": "{{explanation_2}}"},
{"id": "{{node_id_3}}", "content": {"type": "{{node_type_3}}", "content": "{{node_content_3}}"}, "correct_order": 3, "explanation": "{{explanation_3}}"}
],
"arrow_labels": [
{"id": "{{arrow_id_1}}", "from_order": 1, "to_order": 2, "label": "{{arrow_label_1}}"},
{"id": "{{arrow_id_2}}", "from_order": 2, "to_order": 3, "label": "{{arrow_label_2}}"}
],
"node_distractors": [
{"id": "{{distractor_id_1}}", "content": {"type": "{{distractor_type_1}}", "content": "{{distractor_content_1}}"}, "explanation": "{{explanation_distractor_1}}"}
]
}
}
}
]

[PAYLOAD_RULES]

1. correct_order values must be unique integers starting from 1 with no gaps.
2. Each arrow_label must reference valid from_order and to_order values that exist in chain_nodes.correct_order.
3. Arrow from_order and to_order must be consecutive (to_order = from_order + 1) — linear chain only.
4. node_distractors are plausible but incorrect event/condition nodes that do not belong in the chain.
5. Item content types must be valid (text|latex). If it contains latex or math, use $$ before and after.
6. All explanation must explain why the arrow is correctly/wrongly connected to the nodes.
7. All item in the same game must differ from each other and differ from distractors. Do not give the same value to items or distractors.
8. All string values must be properly JSON escaped (\n \\ \" \').
9. Total chain_nodes >= 3; Maximum total chain_nodes = 7.
10. Total arrow_labels = Total chain_nodes − 1.
11. Total node_distractors >= 0; Maximum = 2.
12. CRITICAL — Verify arrow count: if you have 5 chain_nodes, you need EXACTLY 4 arrow_labels. Each arrow must be consecutive (to_order = from_order + 1). No skipping.

[VALIDATION_CHECKLIST]

BEFORE outputting, verify each of these. If ANY fails, fix the JSON:
- arrow_labels count == chain_nodes count - 1?
- Every arrow connects consecutive nodes (to_order = from_order + 1)?
- No arrow skips a node (e.g. from 2 to 4 is INVALID)?

[COMMON_MISTAKES]

DO NOT make these errors:
- Having 5 chain_nodes but 5 arrow_labels. You need chain_nodes - 1 arrows.
- Creating an arrow from node 2 to node 4 (skips node 3). Arrows must be consecutive.
