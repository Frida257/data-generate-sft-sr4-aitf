[TASK]
Generate EXACTLY a content for step-by-step simulator game in JSON format.

[OUTPUT_SCHEMA]
[
{
"game_type": "step_by_step_simulator",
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
"stages": [
{
"stage_id": "{{stage_id_1}}",
"stage_order": 1,
"stage_label": "{{stage_label_1}}",
"instruction": "{{stage_instruction_1}}",
"slots": [
{"id": "{{slot_id_1}}", "label": "{{slot_label_1}}"}
],
"items": [
{"id": "{{item_id_1}}", "content": {"type": "{{item_type_1}}", "content": "{{item_content_1}}"}, "slot_target": "{{slot_id_1}}", "explanation": "{{explanation_1}}"}
],
"stage_distractors": [
{"id": "{{distractor_id_1}}", "type": "{{distractor_type_1}}", "content": "{{distractor_content_1}}", "explanation": "{{explanation_distractor_1}}"}
]
},
{
"stage_id": "{{stage_id_2}}",
"stage_order": 2,
"stage_label": "{{stage_label_2}}",
"instruction": "{{stage_instruction_2}}",
"slots": [
{"id": "{{slot_id_2}}", "label": "{{slot_label_2}}"}
],
"items": [
{"id": "{{item_id_2}}", "content": {"type": "{{item_type_2}}", "content": "{{item_content_2}}"}, "slot_target": "{{slot_id_2}}" , "explanation": "{{explanation_2}}"}
],
"stage_distractors": [
{"id": "{{distractor_id_2}}", "type": "{{distractor_type_2}}", "content": "{{distractor_content_2}}", "explanation": "{{explanation_distractor_2}}"}
]
}
]
}
}
}
]

[PAYLOAD_RULES]

1. stage_order values must be unique integers starting from 1 with no gaps.
2. Each stage is locked until the previous stage is completed correctly — enforce via stage_order sequence.
3. Each item within a stage must have a valid slot_target matching a slot ID within the same stage.
4. stage_distractors per stage must use IDs different from items and slots in that stage.
5. Item content types must be valid (text|latex). If it contains latex or math, use $$ before and after.
6. All explanation must explain why the item is correctly/wrongly matched with the slot.
7. All item in the same stage must differ from each other and differ from distractors. Do not give the same value to items or distractors.
8. All string values must be properly JSON escaped (\n \\ \" \').
9. Total stages >= 2; Maximum total stages = 3.
10. Total items per stage >= 1; Maximum items per stage = 4.
11. Total slots per stage = Total items per stage.
12. Total stage_distractors per stage >= 0; Maximum = 2.
13. CRITICAL — Every stage_distractor MUST have a non-empty `explanation` field explaining why it is wrong. A distractor without explanation is INVALID.
14. CRITICAL — Each item's `slot_target` MUST reference a slot ID that exists in the same stage's `slots` array. NEVER use `None`, `null`, or a non-existent slot ID as slot_target.

[VALIDATION_CHECKLIST]

BEFORE outputting, verify each of these. If ANY fails, fix the JSON:
- For EACH stage: count(slots) == count(items)? (e.g. 2 slots → exactly 2 items)
- Total stages is 2 or 3? (NOT 4, NOT 5)
- Every item's slot_target exists in that stage's slots array?
- Every stage_distractor has a non-empty `explanation`?
- stage_order values are 1, 2, (3) with no gaps?

[COMMON_MISTAKES]

DO NOT make these errors:
- Creating 1 slot but 3 items in a stage. If you have 3 items, create 3 slots.
- Setting slot_target to "None" or a slot ID from a different stage.
- Omitting the `explanation` field from stage_distractors.
- Creating 4 or 5 stages. Maximum is 3 stages.
