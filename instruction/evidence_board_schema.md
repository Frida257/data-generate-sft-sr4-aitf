[TASK]
Generate EXACTLY a content for evidence board game in JSON format.

[OUTPUT_SCHEMA]
[
{
"game_type": "evidence_board",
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
"central_claim": {
"id": "{{claim_id}}",
"content": {"type": "{{claim_type}}", "content": "{{claim_content}}"}
},
"zones": [
{"id": "zone_support", "label": "Mendukung"},
{"id": "zone_contradict", "label": "Membantah"},
{"id": "zone_irrelevant", "label": "Tidak Relevan"}
],
"evidence_cards": [
{"id": "{{card_id_1}}", "content": {"type": "{{card_type_1}}", "content": "{{card_content_1}}"}, "correct_zone": "zone_support", "explanation": "{{explanation_1}}"},
{"id": "{{card_id_2}}", "content": {"type": "{{card_type_2}}", "content": "{{card_content_2}}"}, "correct_zone": "zone_contradict", "explanation": "{{explanation_2}}"},
{"id": "{{card_id_3}}", "content": {"type": "{{card_type_3}}", "content": "{{card_content_3}}"}, "correct_zone": "zone_irrelevant", "explanation": "{{explanation_3}}"}
]
}
}
}
]

[PAYLOAD_RULES]

1. zones are fixed — always exactly three: zone_support, zone_contradict, zone_irrelevant. Do not modify zone IDs or labels.
2. Each evidence_card must have a correct_zone value of exactly one of: zone_support | zone_contradict | zone_irrelevant.
3. The evidence set must include at least one card per zone — all three zones must be represented.
4. central_claim must be a single, clear, falsifiable or debatable statement.
5. Evidence cards must be factually grounded and unambiguously classifiable into their assigned zone.
6. Item content types must be valid (text|latex). If it contains latex or math, use $$ before and after.
7. All explanation must explain why the tile is correctly matched with the rows and columns.
8. All item in the same game must differ from each other.
9. All string values must be properly JSON escaped (\n \\ \" \').
10. Total evidence_cards >= 6; Maximum total evidence_cards = 12.
11. There are no distractors in this game type — all cards are used and must be correctly placed.
12. Distribution across zones must be reasonably balanced (no zone may hold more than 50% of all cards).
13. CRITICAL — Plan the card distribution BEFORE generating cards. With N total cards, no zone may have more than floor(N/2) cards. For 8 cards: max 4 per zone. For 10 cards: max 5 per zone. A balanced split like 3-3-2 or 4-3-3 is ideal.
14. CRITICAL — ALL THREE zones must have at least 1 card. A game with 0 cards in zone_contradict or zone_irrelevant is INVALID.

[VALIDATION_CHECKLIST]

BEFORE outputting, verify each of these. If ANY fails, fix the JSON:
- At least 1 card with correct_zone = "zone_support"?
- At least 1 card with correct_zone = "zone_contradict"?
- At least 1 card with correct_zone = "zone_irrelevant"?
- No zone has more than floor(total_cards / 2) cards?
- Total evidence_cards is between 6 and 12?

[COMMON_MISTAKES]

DO NOT make these errors:
- Putting 5+ support cards out of 8 total. That's > 50%. Use 3 support, 3 contradict, 2 irrelevant instead.
- Having 0 cards in zone_contradict. Every zone needs at least 1 card.
- Having 0 cards in zone_irrelevant. Every zone needs at least 1 card.
- Creating all evidence as supportive. The game requires genuinely contradicting and irrelevant evidence too.
