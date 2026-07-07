[TASK]
Generate EXACTLY a content for drag-and-build task game in JSON format.

[OUTPUT_SCHEMA]
[
{
"game_type": "drag_and_build",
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
"target_template": {
"slots": [
{"id": "{{slot_id_1}}", "label": "{{slot_label_1}}", "position_index": "{{slot_position_index_1}}"},
{"id": "{{slot_id_2}}", "label": "{{slot_label_2}}", "position_index": "{{slot_position_index_2}}"},
{"id": "{{slot_id_3}}", "label": "{{slot_label_3}}", "position_index": "{{slot_position_index_3}}"}
]
},
"components": [
{"id": "{{component_id_1}}", "content": {"type": "{{component_type_1}}", "content": "{{component_content_1}}"}, "slot_target": "{{slot_id_1}}", "explanation": "{{explanation_1}}"},
{"id": "{{component_id_2}}", "content": {"type": "{{component_type_2}}", "content": "{{component_content_2}}"}, "slot_target": "{{slot_id_2}}", "explanation": "{{explanation_2}}"},
{"id": "{{component_id_3}}", "content": {"type": "{{component_type_3}}", "content": "{{component_content_3}}"}, "slot_target": "{{slot_id_3}}", "explanation": "{{explanation_3}}"}
],
"component_distractors": [
{"id": "{{distractor_id_1}}", "type": "{{distractor_type_1}}", "content": "{{distractor_content_1}}","explanation":"{{explanation_distractor_1}}"},
{"id": "{{distractor_id_2}}", "type": "{{distractor_type_2}}", "content": "{{distractor_content_2}}","explanation":"{{explanation_distractor_2}}"}
]
}
}
}
]

[PAYLOAD_RULES]

1. Each component must have a valid slot_target matching an existing slot ID in target_template.slots.
2. Each slot ID must be targeted by exactly one component — no slot may receive two components.
3. position_index is the order number of the slot in the final assembled output.
4. component_distractors are plausible but incorrect components that do not belong in any slot.
5. Distractors must use different IDs from components and slots.
6. Item content types must be valid (text|latex). If it contains latex or math, use $$ before and after.
7. All explanation must explain why the component is correctly/wrongly matched with the slot.
8. All item in the same game must differ from each other and differ from distractors. Do not give the same value to items or distractors.
9. All item must have connection to each other.
10. All string values must be properly JSON escaped (\n \\ \" \').
11. Total components >= 3; Maximum total components = 6.
12. Total slots = Total components.
13. Total component_distractors >= 0; Maximum = 2.
14. CRITICAL — Every component_distractor MUST have a non-empty `explanation` field explaining why it does not belong. A distractor without explanation is INVALID.

[VALIDATION_CHECKLIST]

BEFORE outputting, verify each of these. If ANY fails, fix the JSON:
- Total slots == Total components? (e.g. 4 components → exactly 4 slots)
- Total components is between 3 and 6?
- Every component's slot_target matches a slot ID in target_template.slots?
- Every component_distractor has a non-empty `explanation`?

[COMMON_MISTAKES]

DO NOT make these errors:
- Creating 3 slots but 5 components. Slots MUST equal components.
- Creating 4 slots but 6 components. Slots MUST equal components.
- Omitting the `explanation` field from component_distractors.
