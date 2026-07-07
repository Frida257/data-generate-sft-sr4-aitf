[TASK]
Generate EXACTLY a content for label the diagram game in JSON format.

[OUTPUT_SCHEMA]
[
{
"game_type": "label_the_diagram",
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
"diagram": {
"type": "{{diagram_type}}",
"description": "{{diagram_description}}"
},
"label_tiles": [
{"id": "{{label_id_1}}", "content": {"type": "{{label_type_1}}", "content": "{{label_content_1}}"}, "slot_target": "{{label_slot_target_1}}"},
{"id": "{{label_id_2}}", "content": {"type": "{{label_type_2}}", "content": "{{label_content_2}}"}, "slot_target": "{{label_slot_target_2}}"},
{"id": "{{label_id_3}}", "content": {"type": "{{label_type_3}}", "content": "{{label_content_3}}"}, "slot_target": "{{label_slot_target_3}}"}
],
"slots": [
{"id": "{{slot_id_1}}", "position_hint": "{{slot_position_hint_1}}"},
{"id": "{{slot_id_2}}", "position_hint": "{{slot_position_hint_2}}"},
{"id": "{{slot_id_3}}", "position_hint": "{{slot_position_hint_3}}"}
],
"label_distractors": [
{"id": "{{distractor_id_1}}", "type": "{{distractor_type_1}}", "content": "{{distractor_content_1}}"},
{"id": "{{distractor_id_2}}", "type": "{{distractor_type_2}}", "content": "{{distractor_content_2}}"}
]
}
}
}
]

[PAYLOAD_RULES]

1. Each label_tile must have a valid slot_target that matches an existing slot ID.
2. Slots must include a position_hint that describes where the slot appears on the diagram (e.g. "top-left", "nucleus center", "arrow tip").
3. diagram.type must be one of: anatomy | graph | map | structure | cycle | process.
4. diagram.description must be detailed enough for the renderer to reconstruct the visual accurately.
5. Distractors must use different IDs from label_tiles and slots.
6. Item content types must be valid (text|latex). If it contains latex or math, use $$ before and after.
7. All item in the same game must differ from each other and differ from distractors. Do not give the same value to items or distractors.
8. All string values must be properly JSON escaped (\n \\ \" \').
9. Total label_tiles >= 3; Maximum total label_tiles = 8.
10. Total label_distractors <= 3; Total label_distractors >= 0; Total label_distractors <= Total label_tiles.
11. Total slots = Total label_tiles.
