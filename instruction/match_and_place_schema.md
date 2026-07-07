[TASK]
Generate EXACTLY a content for match_and_place game in JSON format.

[OUTPUT_SCHEMA]
[
{
"game_type": "match_and_place",
"game": {
"title": "{{title}}",
"story": "{{story}}",
"visual_theme": "{{visual_theme}}",
"win_message": "{{win_message}}",
"lose_message": "{{lose_message}}",
"payload": {
"text_size": "{{text_size}}",
"template_description": "{{template_description}}",
"items": [
{"id": "{{item_id_1}}", "content": {"type": "{{item_type_1}}", "content": "{{item_content_1}}"}, "slot_target": "{{item_slot_target_1}}", "explanation" : "{{explanation_1}}"},
{"id": "{{item_id_2}}", "content": {"type": "{{item_type_2}}", "content": "{{item_content_2}}"}, "slot_target": "{{item_slot_target_2}}", "explanation" : "{{explanation_2}}"},
{"id": "{{item_id_3}}", "content": {"type": "{{item_type_3}}", "content": "{{item_content_3}}"}, "slot_target": "{{item_slot_target_3}}", "explanation" : "{{explanation_3}}"}
],
"slots": [
{"id": "{{slot_id_1}}", "label": "{{slot_label_1}}"},
{"id": "{{slot_id_2}}", "label": "{{slot_label_2}}"},
{"id": "{{slot_id_3}}", "label": "{{slot_label_3}}"}
],
"item_distractors": [
{"id": "{{distractor_id_1}}", "type": "{{distractor_type_1}}", "content": "{{distractor_content_1}}", "explanation": "{{explanation_distractor_1}}"},
{"id": "{{distractor_id_2}}", "type": "{{distractor_type_2}}", "content": "{{distractor_content_2}}", "explanation": "{{explanation_distractor_2}}"},
{"id": "{{distractor_id_3}}", "type": "{{distractor_type_3}}", "content": "{{distractor_content_3}}", "explanation": "{{explanation_distractor_3}}"}
]
}
}
}
]

[PAYLOAD_RULES]

1. All items and slots must use the same ID format and nesting structure.
2. Each item must have a valid slot_target that matches an existing slot ID.
3. Distractors must use different IDs from items and slots.
4. Item content types must be valid (text|latex). If it contains latex or math, use $$ before and after.
5. All explanation must explain why the item is correctly/wrongly matched with the slot.
6. All item in the same game must differ from each other and differ from distractors. Do not give the same value to items or distractors.
7. All string values must be properly JSON escaped (\n \\ \" \').
8. Item and distractor must be a term while the slots must be a definition or description.
9. Total items >= 3; Maximum Total items = 7.
10. Total distractors <= 3; Total distractors >= 0; Total distractors <= Total items.
11. Total slots = Total items.
12. CRITICAL — Every item_distractor MUST have a non-empty `explanation` field explaining why it is a wrong match. A distractor without explanation is INVALID.

[VALIDATION_CHECKLIST]

BEFORE outputting, verify each of these. If ANY fails, fix the JSON:
- Total slots == Total items? (e.g. 3 items → exactly 3 slots)
- Every item's slot_target matches an existing slot ID?
- Every item_distractor has a non-empty `explanation`?
- Total items is between 3 and 7?

[COMMON_MISTAKES]

DO NOT make these errors:
- Creating 3 slots but 6 items, or 2 slots but 4 items. Slots MUST equal items.
- Creating 5 slots but 4 items. Slots MUST equal items.
- Omitting the `explanation` field from item_distractors.
