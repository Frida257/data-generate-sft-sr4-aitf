# Game Content Generation Rules

## Pedagogical Framework

| Level  | Cognitive Domain            | Design Principle                                                                             | Source                                                                    |
| ------ | --------------------------- | -------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| **L1** | C1–C2 (Remember–Understand) | Instant challenge triggers confidence via fast recognition loops                             | Plass, Homer & Kinzer (2015) — _Foundations of Game-Based Learning_       |
| **L2** | C3 (Apply)                  | Scaffolding components (hard/soft) reduce cognitive load during construction tasks           | Yang (2023) — _Scaffolding DGBL & Cognitive Style_                        |
| **L3** | C4–C5 (Analyze–Evaluate)    | Simulation + decision-making scenarios trigger procedural understanding and analytical depth | Makri & Vlachopoulos (2017) — _Games and Simulations in Higher Education_ |

---

## LEVEL 1 — FastMatch & Recognition Games

> **Design Principle:** Instant, low-friction challenges that produce immediate success feedback to build learner confidence. All answers are visible on screen — the task is recognition and spatial location, not recall.
> **Bloom's Target:** C1 (Remember) — C2 (Understand)
> **Applicable Game Types:** #1 Matching Pairs · #2 Label the Diagram

---

### Game Type 1 — Matching Pairs

[TASK]
Generate EXACTLY a content for matching pairs game in JSON format.

[OUTPUT_SCHEMA]
[
{
"game_type": "matching_pairs",
"game": {
"learning_objectives": "{{learning_objectives}}",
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
"items": [
{"id": "{{item_id_1}}", "content": {"type": "{{item_type_1}}", "content": "{{item_content_1}}"}, "slot_target": "{{item_slot_target_1}}"},
{"id": "{{item_id_2}}", "content": {"type": "{{item_type_2}}", "content": "{{item_content_2}}"}, "slot_target": "{{item_slot_target_2}}"},
{"id": "{{item_id_3}}", "content": {"type": "{{item_type_3}}", "content": "{{item_content_3}}"}, "slot_target": "{{item_slot_target_3}}"}
],
"slots": [
{"id": "{{slot_id_1}}", "label": "{{slot_label_1}}"},
{"id": "{{slot_id_2}}", "label": "{{slot_label_2}}"},
{"id": "{{slot_id_3}}", "label": "{{slot_label_3}}"}
],
"item_distractors": [
{"id": "{{distractor_id_1}}", "type": "{{distractor_type_1}}", "content": "{{distractor_content_1}}"},
{"id": "{{distractor_id_2}}", "type": "{{distractor_type_2}}", "content": "{{distractor_content_2}}"},
{"id": "{{distractor_id_3}}", "type": "{{distractor_type_3}}", "content": "{{distractor_content_3}}"}
]
}
}
}
]

[PAYLOAD_RULES]

1. All items and slots must use the same ID format and nesting structure.
2. Each item must have a valid slot_target that matches an existing slot ID.
3. Distractors must use different IDs from items and slots.
4. Item content types must be valid (text|image|latex). If it contains latex or math, use $$ before and after.
5. All string values must be properly JSON escaped (\n \\ \" \').
6. Total items >= 3; Maximum total items = 7.
7. Total distractors <= 3; Total distractors >= 0; Total distractors <= Total items.
8. Total slots = Total items.
   [L1_DESIGN_RULES]
   L1-1. Pairs must be factually unambiguous — each item maps to exactly one correct slot with no possible double interpretation.
   L1-2. Distractor content must be from the same semantic domain as items but clearly distinguishable on inspection (no trick differences).
   L1-3. Keep item content concise (≤ 8 words per text item) to support fast visual scanning.
   L1-4. story and visual_theme must establish an encouraging, low-stakes context (e.g. exploration, discovery, sorting mission).
   L1-5. win_message must be celebratory and confidence-affirming; lose_message must be gentle and invite retry without penalty framing.

[STRICT_OUTPUT_RULES]

- Return raw JSON only.
- No markdown.
- No additional commentary.
- DO NOT add new fields outside the schema.

---

### Game Type 2 — Label the Diagram

[TASK]
Generate EXACTLY a content for label the diagram game in JSON format.

[OUTPUT_SCHEMA]
[
{
"game_type": "label_the_diagram",
"game": {
"learning_objectives": "{{learning_objectives}}",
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

1. Each label_tile must have a valid slot_target matching an existing slot ID.
2. Slots must include a position_hint describing where the slot appears on the diagram (e.g. "top-left", "nucleus center", "arrow tip").
3. diagram.type must be one of: anatomy | graph | map | structure | cycle | process.
4. diagram.description must be detailed enough for the renderer to reconstruct the visual accurately.
5. Distractors must use different IDs from label_tiles and slots.
6. Item content types must be valid (text|image|latex). If it contains latex or math, use $$ before and after.
7. All string values must be properly JSON escaped (\n \\ \" \').
8. Total label_tiles >= 3; Maximum total label_tiles = 8.
9. Total label_distractors <= 3; Total label_distractors >= 0; Total label_distractors <= Total label_tiles.
10. Total slots = Total label_tiles.
    [L1_DESIGN_RULES]
    L1-1. The diagram must depict a well-known, visually distinct structure where each slot location is spatially obvious from the diagram itself.
    L1-2. Label text must be single-term or short-phrase (≤ 6 words) — no definitions or descriptions as labels.
    L1-3. position_hint must use clear anatomical or spatial language that matches what a learner would naturally see on the diagram.
    L1-4. Distractors must be from the same domain as the diagram but belong to a different part/structure not shown.
    L1-5. story and visual_theme must frame the task as an observation or exploration mission to trigger curiosity, not anxiety.
    L1-6. win_message must reinforce correct naming as a genuine achievement; lose_message must redirect without labeling the learner as wrong.

[STRICT_OUTPUT_RULES]

- Return raw JSON only.
- No markdown.
- No additional commentary.
- DO NOT add new fields outside the schema.

---

## LEVEL 2 — Scaffolded Construction Games

> **Design Principle:** Provide visible helper components (scaffolds) alongside the task so learners can manage cognitive load while building relational understanding. Hard scaffolds are fixed structural guides; soft scaffolds are optional hints. Both improve outcomes over non-scaffolded conditions.
> **Bloom's Target:** C3 (Apply)
> **Applicable Game Types:** #3 Concept Map Assembler · #4 Comparison Matrix · #5 Cause-and-Effect Chain

---

### Game Type 3 — Concept Map Assembler

[TASK]
Generate EXACTLY a content for concept map assembler game in JSON format.

[OUTPUT_SCHEMA]
[
{
"game_type": "concept_map_assembler",
"game": {
"learning_objectives": "{{learning_objectives}}",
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
"scaffold": {
"type": "{{scaffold_type}}",
"hint": "{{scaffold_hint}}"
},
"nodes": [
{"id": "{{node_id_1}}", "label": "{{node_label_1}}", "type": "concept"},
{"id": "{{node_id_2}}", "label": "{{node_label_2}}", "type": "concept"},
{"id": "{{node_id_3}}", "label": "{{node_label_3}}", "type": "concept"}
],
"correct_edges": [
{"id": "{{edge_id_1}}", "from": "{{node_id_source_1}}", "to": "{{node_id_target_1}}", "label": "{{edge_label_1}}"},
{"id": "{{edge_id_2}}", "from": "{{node_id_source_2}}", "to": "{{node_id_target_2}}", "label": "{{edge_label_2}}"}
],
"edge_label_distractors": [
"{{distractor_edge_label_1}}",
"{{distractor_edge_label_2}}"
]
}
}
}
]

[PAYLOAD_RULES]

1. All node IDs referenced in correct_edges (from/to) must exist in the nodes array.
2. Each edge must have a directional label describing the relationship (e.g. "menyebabkan", "menghasilkan", "terdiri dari").
3. edge_label_distractors are plausible but incorrect relationship labels drawn from the same domain.
4. No self-loops allowed (from and to must be different node IDs).
5. No duplicate edges (same from-to pair must not appear more than once).
6. Content types must be valid (text|latex). If it contains latex or math, use $$ before and after.
7. All string values must be properly JSON escaped (\n \\ \" \').
8. Total nodes >= 3; Maximum total nodes = 8.
9. Total correct_edges >= 2; Maximum total correct_edges = 10.
10. Total edge_label_distractors >= 0; Maximum = 4.
    [L2_DESIGN_RULES]
    L2-1. scaffold.type must be one of: hard | soft. - hard = a partially pre-built map with some nodes already placed and some edges pre-drawn; learner completes the missing parts. - soft = an optional reference panel (e.g. a concept glossary or a worked example of one edge) available on demand.
    L2-2. scaffold.hint must describe the scaffold content in enough detail for the renderer to display it correctly.
    L2-3. The concept map must represent a clearly bounded relational system (not an open-ended topic) so the completion condition is unambiguous.
    L2-4. Edge labels must use domain-accurate relationship language; avoid vague labels like "berhubungan dengan".
    L2-5. Nodes must vary in abstraction level (at least one superordinate concept, at least one subordinate concept) to require genuine relational thinking.
    L2-6. win_logic must require all correct_edges to be present and correctly directed; partial completion does not trigger win.

[STRICT_OUTPUT_RULES]

- Return raw JSON only.
- No markdown.
- No additional commentary.
- DO NOT add new fields outside the schema.

---

### Game Type 4 — Comparison Matrix

[TASK]
Generate EXACTLY a content for comparison matrix game in JSON format.

[OUTPUT_SCHEMA]
[
{
"game_type": "comparison_matrix",
"game": {
"learning_objectives": "{{learning_objectives}}",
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
"scaffold": {
"type": "{{scaffold_type}}",
"hint": "{{scaffold_hint}}"
},
"rows": [
{"id": "{{row_id_1}}", "label": "{{row_label_1}}"},
{"id": "{{row_id_2}}", "label": "{{row_label_2}}"}
],
"columns": [
{"id": "{{col_id_1}}", "label": "{{col_label_1}}"},
{"id": "{{col_id_2}}", "label": "{{col_label_2}}"}
],
"descriptor_tiles": [
{"id": "{{tile_id_1}}", "content": {"type": "{{tile_type_1}}", "content": "{{tile_content_1}}"}, "target_row": "{{row_id}}", "target_col": "{{col_id}}"},
{"id": "{{tile_id_2}}", "content": {"type": "{{tile_type_2}}", "content": "{{tile_content_2}}"}, "target_row": "{{row_id}}", "target_col": "{{col_id}}"},
{"id": "{{tile_id_3}}", "content": {"type": "{{tile_type_3}}", "content": "{{tile_content_3}}"}, "target_row": "{{row_id}}", "target_col": "{{col_id}}"}
],
"tile_distractors": [
{"id": "{{distractor_id_1}}", "type": "{{distractor_type_1}}", "content": "{{distractor_content_1}}"},
{"id": "{{distractor_id_2}}", "type": "{{distractor_type_2}}", "content": "{{distractor_content_2}}"}
]
}
}
}
]

[PAYLOAD_RULES]

1. Each descriptor_tile must have a valid target_row matching an existing row ID and a valid target_col matching an existing column ID.
2. Each (target_row, target_col) cell pair must be unique — one tile per cell.
3. Total tiles must equal total rows × total columns (grid must be fully fillable).
4. Distractors must use different IDs from descriptor_tiles, rows, and columns.
5. Content types must be valid (text|image|latex). If it contains latex or math, use $$ before and after.
6. All string values must be properly JSON escaped (\n \\ \" \').
7. Total rows >= 2; Maximum total rows = 5.
8. Total columns >= 2; Maximum total columns = 4.
9. Total tile_distractors >= 0; Maximum = 4.
   [L2_DESIGN_RULES]
   L2-1. scaffold.type must be one of: hard | soft. - hard = one or more cells pre-filled as fixed anchors to establish the comparison pattern. - soft = a reference table or comparison guide visible on demand that shows one complete row as an example.
   L2-2. scaffold.hint must describe exactly which cell(s) are pre-filled (hard) or what the reference content shows (soft).
   L2-3. Row and column headers must represent genuinely contrastable dimensions — avoid headers that make cell content trivially obvious.
   L2-4. Descriptor tiles must use parallel grammatical structure across all cells in the same column to support pattern recognition.
   L2-5. Distractors must fit the format of the descriptor tiles but belong to a different concept not included in the matrix.
   L2-6. The comparison must serve a clear learning purpose — the matrix structure should reveal a conceptual pattern, not merely list facts.

[STRICT_OUTPUT_RULES]

- Return raw JSON only.
- No markdown.
- No additional commentary.
- DO NOT add new fields outside the schema.

---

### Game Type 5 — Cause-and-Effect Chain

[TASK]
Generate EXACTLY a content for cause-and-effect chain game in JSON format.

[OUTPUT_SCHEMA]
[
{
"game_type": "cause_and_effect_chain",
"game": {
"learning_objectives": "{{learning_objectives}}",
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
"scaffold": {
"type": "{{scaffold_type}}",
"hint": "{{scaffold_hint}}"
},
"chain_nodes": [
{"id": "{{node_id_1}}", "content": {"type": "{{node_type_1}}", "content": "{{node_content_1}}"}, "correct_order": 1},
{"id": "{{node_id_2}}", "content": {"type": "{{node_type_2}}", "content": "{{node_content_2}}"}, "correct_order": 2},
{"id": "{{node_id_3}}", "content": {"type": "{{node_type_3}}", "content": "{{node_content_3}}"}, "correct_order": 3}
],
"arrow_labels": [
{"id": "{{arrow_id_1}}", "from_order": 1, "to_order": 2, "label": "{{arrow_label_1}}"},
{"id": "{{arrow_id_2}}", "from_order": 2, "to_order": 3, "label": "{{arrow_label_2}}"}
],
"arrow_label_distractors": [
"{{distractor_arrow_label_1}}",
"{{distractor_arrow_label_2}}"
],
"node_distractors": [
{"id": "{{distractor_id_1}}", "content": {"type": "{{distractor_type_1}}", "content": "{{distractor_content_1}}"}}
]
}
}
}
]

[PAYLOAD_RULES]

1. correct_order values must be unique integers starting from 1 with no gaps.
2. Each arrow_label must reference valid from_order and to_order that exist in chain_nodes.correct_order.
3. Arrow from_order and to_order must be consecutive (to_order = from_order + 1) — linear chain only.
4. arrow_label_distractors are plausible but incorrect causal relationship labels.
5. node_distractors are plausible but incorrect event/condition nodes that do not belong in the chain.
6. Content types must be valid (text|image|latex). If it contains latex or math, use $$ before and after.
7. All string values must be properly JSON escaped (\n \\ \" \').
8. Total chain_nodes >= 3; Maximum total chain_nodes = 7.
9. Total arrow_labels = Total chain_nodes − 1.
10. Total node_distractors >= 0; Maximum = 3.
11. Total arrow_label_distractors >= 0; Maximum = 3.
    [L2_DESIGN_RULES]
    L2-1. scaffold.type must be one of: hard | soft. - hard = first node and last node are pre-placed on the canvas; learner fills the middle chain. - soft = a causal vocabulary panel listing available relationship terms (including arrow_labels and distractors) with brief definitions shown on demand.
    L2-2. scaffold.hint must describe exactly what is pre-placed (hard) or what vocabulary is shown (soft).
    L2-3. Each node content must describe a discrete, datable event or condition — avoid vague process descriptions.
    L2-4. Arrow labels must articulate the mechanism of causation, not just sequence (e.g. "mengakibatkan penurunan" not just "lalu").
    L2-5. Node distractors must be from the same historical/scientific domain but represent a parallel chain or an unrelated event.
    L2-6. The chain must have a clear start trigger and a clear terminal consequence to give the task a bounded, solvable structure.

[STRICT_OUTPUT_RULES]

- Return raw JSON only.
- No markdown.
- No additional commentary.
- DO NOT add new fields outside the schema.

---

## LEVEL 3 — Simulation & Decision Games

> **Design Principle:** Integrate simulation scenarios with branching decision points. Learners must execute, evaluate, or repair complex procedures under realistic conditions, mirroring the cognitive demands of real-world professional tasks. Positive impact is found on cognitive, behavioural, and affective learning outcomes.
> **Bloom's Target:** C4 (Analyze) — C5 (Evaluate)
> **Applicable Game Types:** #6 Step-by-Step Simulator · #7 Error Correction Challenge · #8 Drag-and-Build Task · #9 Evidence Board

---

### Game Type 6 — Step-by-Step Simulator

[TASK]
Generate EXACTLY a content for step-by-step simulator game in JSON format.

[OUTPUT_SCHEMA]
[
{
"game_type": "step_by_step_simulator",
"game": {
"learning_objectives": "{{learning_objectives}}",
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
"scenario_context": "{{scenario_context}}",
"stages": [
{
"stage_id": "{{stage_id_1}}",
"stage_order": 1,
"stage_label": "{{stage_label_1}}",
"instruction": "{{stage_instruction_1}}",
"decision_rationale": "{{decision_rationale_1}}",
"slots": [
{"id": "{{slot_id_1}}", "label": "{{slot_label_1}}"}
],
"items": [
{"id": "{{item_id_1}}", "content": {"type": "{{item_type_1}}", "content": "{{item_content_1}}"}, "slot_target": "{{slot_id_1}}"}
],
"stage_distractors": [
{"id": "{{distractor_id_1}}", "type": "{{distractor_type_1}}", "content": "{{distractor_content_1}}"}
]
},
{
"stage_id": "{{stage_id_2}}",
"stage_order": 2,
"stage_label": "{{stage_label_2}}",
"instruction": "{{stage_instruction_2}}",
"decision_rationale": "{{decision_rationale_2}}",
"slots": [
{"id": "{{slot_id_2}}", "label": "{{slot_label_2}}"}
],
"items": [
{"id": "{{item_id_2}}", "content": {"type": "{{item_type_2}}", "content": "{{item_content_2}}"}, "slot_target": "{{slot_id_2}}"}
],
"stage_distractors": [
{"id": "{{distractor_id_2}}", "type": "{{distractor_type_2}}", "content": "{{distractor_content_2}}"}
]
}
]
}
}
}
]

[PAYLOAD_RULES]

1. stage_order values must be unique integers starting from 1 with no gaps.
2. Each stage is locked until the previous stage is completed correctly.
3. Each item within a stage must have a valid slot_target matching a slot ID within the same stage.
4. stage_distractors per stage must use IDs different from items and slots in that stage.
5. Content types must be valid (text|image|latex). If it contains latex or math, use $$ before and after.
6. All string values must be properly JSON escaped (\n \\ \" \').
7. Total stages >= 2; Maximum total stages = 5.
8. Total items per stage >= 1; Maximum items per stage = 4.
9. Total slots per stage = Total items per stage.
10. Total stage_distractors per stage >= 0; Maximum = 3.
    [L3_DESIGN_RULES]
    L3-1. scenario_context must describe a realistic professional or real-world situation that gives the procedure meaningful stakes (e.g. clinical diagnosis, engineering fault check, legal review).
    L3-2. decision_rationale per stage must explain WHY this step must happen at this point in the sequence — not just what to do, but the analytical reasoning behind the order.
    L3-3. Stage distractors must represent plausible but procedurally incorrect choices — components from a different stage, a skipped prerequisite, or a common practitioner error.
    L3-4. The locked-stage progression must mirror genuine procedural dependency (each stage output feeds into the next stage's input).
    L3-5. win_logic must require all stages to be completed in the correct sequence with the correct items; out-of-order completion must not trigger a win.
    L3-6. lose_logic must identify which stage failed and surface the decision_rationale as corrective feedback.

[STRICT_OUTPUT_RULES]

- Return raw JSON only.
- No markdown.
- No additional commentary.
- DO NOT add new fields outside the schema.

---

### Game Type 7 — Error Correction Challenge

[TASK]
Generate EXACTLY a content for error correction challenge game in JSON format.

[OUTPUT_SCHEMA]
[
{
"game_type": "error_correction_challenge",
"game": {
"learning_objectives": "{{learning_objectives}}",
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
"scenario_context": "{{scenario_context}}",
"error_type_focus": "{{error_type_focus}}",
"worked_solution": [
{"id": "{{element_id_1}}", "content": {"type": "{{element_type_1}}", "content": "{{element_content_1}}"}, "is_error": false},
{"id": "{{element_id_2}}", "content": {"type": "{{element_type_2}}", "content": "{{element_content_2}}"}, "is_error": true, "correction_target": "{{correction_tile_id_1}}", "error_explanation": "{{error_explanation_1}}"},
{"id": "{{element_id_3}}", "content": {"type": "{{element_type_3}}", "content": "{{element_content_3}}"}, "is_error": false},
{"id": "{{element_id_4}}", "content": {"type": "{{element_type_4}}", "content": "{{element_content_4}}"}, "is_error": true, "correction_target": "{{correction_tile_id_2}}", "error_explanation": "{{error_explanation_2}}"}
],
"correction_bank": [
{"id": "{{correction_tile_id_1}}", "content": {"type": "{{correction_type_1}}", "content": "{{correction_content_1}}"}},
{"id": "{{correction_tile_id_2}}", "content": {"type": "{{correction_type_2}}", "content": "{{correction_content_2}}"}},
],
"correction_distractors": [
{"id": "{{distractor_id_1}}", "type": "{{distractor_type_1}}", "content": "{{distractor_content_1}}"},
{"id": "{{distractor_id_2}}", "type": "{{distractor_type_2}}", "content": "{{distractor_content_2}}"}
]
}
}
}
]

[PAYLOAD_RULES]

1. Elements with is_error: true must include correction_target (matching a correction_bank ID) and error_explanation.
2. Elements with is_error: false must NOT include correction_target or error_explanation.
3. Each correction_target must map to exactly one tile in correction_bank.
4. correction_distractors are plausible but incorrect correction tiles that do not fix any error.
5. Distractors must use different IDs from worked_solution elements and correction_bank.
6. Content types must be valid (text|image|latex). If it contains latex or math, use $$ before and after.
7. All string values must be properly JSON escaped (\n \\ \" \').
8. Total worked_solution elements >= 4; Maximum = 10.
9. Total errors (is_error: true) >= 2; Maximum errors = 3.
10. Total correction_bank tiles = Total errors.
11. Total correction_distractors >= 0; Maximum = 3.
    [L3_DESIGN_RULES]
    L3-1. scenario_context must frame the worked solution as a professional document or procedure output that a practitioner would realistically review (e.g. a lab report, a calculation sheet, a legal clause, a diagnostic protocol).
    L3-2. error_type_focus must specify the category of errors embedded (e.g. "conceptual errors", "unit conversion errors", "procedural sequence errors", "logical fallacies") so errors form a coherent analytical challenge rather than random mistakes.
    L3-3. Errors must require genuine analytical judgment to detect — avoid surface-level typos or obvious numerical errors; errors should be defensible wrong choices a learner might genuinely make.
    L3-4. error_explanation per errored element must articulate the analytical reasoning for why the element is wrong, not just what the correct answer is.
    L3-5. correction_distractors must represent alternative "fixes" that address the wrong element or fix the right element incorrectly.
    L3-6. win_logic must require both correct flagging (tap) AND correct replacement (drag) of all errors; partial correction does not trigger win.

[STRICT_OUTPUT_RULES]

- Return raw JSON only.
- No markdown.
- No additional commentary.
- DO NOT add new fields outside the schema.

---

### Game Type 8 — Drag-and-Build Task

[TASK]
Generate EXACTLY a content for drag-and-build task game in JSON format.

[OUTPUT_SCHEMA]
[
{
"game_type": "drag_and_build",
"game": {
"learning_objectives": "{{learning_objectives}}",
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
"scenario_context": "{{scenario_context}}",
"output_standard": "{{output_standard}}",
"target_template": {
"description": "{{target_template_description}}",
"slots": [
{"id": "{{slot_id_1}}", "label": "{{slot_label_1}}", "position_hint": "{{slot_position_hint_1}}", "slot_rationale": "{{slot_rationale_1}}"},
{"id": "{{slot_id_2}}", "label": "{{slot_label_2}}", "position_hint": "{{slot_position_hint_2}}", "slot_rationale": "{{slot_rationale_2}}"},
{"id": "{{slot_id_3}}", "label": "{{slot_label_3}}", "position_hint": "{{slot_position_hint_3}}", "slot_rationale": "{{slot_rationale_3}}"}
]
},
"components": [
{"id": "{{component_id_1}}", "content": {"type": "{{component_type_1}}", "content": "{{component_content_1}}"}, "slot_target": "{{slot_id_1}}"},
{"id": "{{component_id_2}}", "content": {"type": "{{component_type_2}}", "content": "{{component_content_2}}"}, "slot_target": "{{slot_id_2}}"},
{"id": "{{component_id_3}}", "content": {"type": "{{component_type_3}}", "content": "{{component_content_3}}"}, "slot_target": "{{slot_id_3}}"}
],
"component_distractors": [
{"id": "{{distractor_id_1}}", "type": "{{distractor_type_1}}", "content": "{{distractor_content_1}}"},
{"id": "{{distractor_id_2}}", "type": "{{distractor_type_2}}", "content": "{{distractor_content_2}}"}
]
}
}
}
]

[PAYLOAD_RULES]

1. Each component must have a valid slot_target matching an existing slot ID in target_template.slots.
2. Each slot ID must be targeted by exactly one component.
3. position_hint describes where the slot appears in the final assembled output.
4. component_distractors are plausible but incorrect components that do not belong in any slot.
5. Distractors must use different IDs from components and slots.
6. Content types must be valid (text|image|latex). If it contains latex or math, use $$ before and after.
7. All string values must be properly JSON escaped (\n \\ \" \').
8. Total components >= 3; Maximum total components = 8.
9. Total slots = Total components.
10. Total component_distractors >= 0; Maximum = 4.
    [L3_DESIGN_RULES]
    L3-1. scenario_context must frame the assembly task as producing a real-world professional output (e.g. a policy brief, a research methodology section, a circuit design, an incident report).
    L3-2. output_standard must define the quality criteria of the assembled output — what makes the completed build correct by professional standards, not just by matching slot IDs.
    L3-3. slot_rationale per slot must explain the analytical reason this component type belongs in this position (not just a label description).
    L3-4. Component content must require evaluation to place correctly — components should not be trivially matched by length or keyword; they must be assessed for fit against the output_standard.
    L3-5. Component distractors must be professionally plausible alternatives — components that would fit a different version of the same document type, or that address the right theme but violate the output_standard.
    L3-6. The assembled output, when completed correctly, must form a coherent and internally consistent professional artifact.

[STRICT_OUTPUT_RULES]

- Return raw JSON only.
- No markdown.
- No additional commentary.
- DO NOT add new fields outside the schema.

---

### Game Type 9 — Evidence Board

[TASK]
Generate EXACTLY a content for evidence board game in JSON format.

[OUTPUT_SCHEMA]
[
{
"game_type": "evidence_board",
"game": {
"learning_objectives": "{{learning_objectives}}",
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
"scenario_context": "{{scenario_context}}",
"evaluation_lens": "{{evaluation_lens}}",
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
{"id": "{{card_id_1}}", "content": {"type": "{{card_type_1}}", "content": "{{card_content_1}}"}, "correct_zone": "zone_support", "evaluation_note": "{{eval_note_1}}"},
{"id": "{{card_id_2}}", "content": {"type": "{{card_type_2}}", "content": "{{card_content_2}}"}, "correct_zone": "zone_contradict", "evaluation_note": "{{eval_note_2}}"},
{"id": "{{card_id_3}}", "content": {"type": "{{card_type_3}}", "content": "{{card_content_3}}"}, "correct_zone": "zone_irrelevant", "evaluation_note": "{{eval_note_3}}"}
]
}
}
}
]

[PAYLOAD_RULES]

1. zones are fixed — always exactly three: zone_support, zone_contradict, zone_irrelevant. Do not modify zone IDs or labels.
2. Each evidence_card must have correct_zone of exactly one of: zone_support | zone_contradict | zone_irrelevant.
3. All three zones must be represented by at least one card.
4. central_claim must be a single, clear, falsifiable or debatable statement.
5. Evidence cards must be factually grounded and unambiguously classifiable into their assigned zone.
6. Content types must be valid (text|image|latex). If it contains latex or math, use $$ before and after.
7. All string values must be properly JSON escaped (\n \\ \" \').
8. Total evidence_cards >= 6; Maximum total evidence_cards = 12.
9. There are no distractors — all cards must be placed.
10. Distribution across zones must be reasonably balanced (no zone may hold more than 50% of all cards).
    [L3_DESIGN_RULES]
    L3-1. scenario_context must frame the board as a real-world evaluative task — a researcher reviewing a hypothesis, a policy analyst assessing a proposal, a doctor evaluating a diagnosis claim.
    L3-2. evaluation_lens must specify the disciplinary standard being applied when sorting evidence (e.g. "standar bukti empiris kuantitatif", "prinsip hukum positif Indonesia", "kriteria diagnostik klinis").
    L3-3. evaluation_note per card must articulate the analytical reasoning for the zone assignment — why this specific evidence supports, contradicts, or is irrelevant to the central_claim under the evaluation_lens.
    L3-4. The central_claim must be genuinely debatable and non-trivial — a claim where a thoughtful learner might initially be uncertain how to categorize some evidence.
    L3-5. Evidence cards in zone_irrelevant must be topically adjacent to the claim (same domain) but logically orthogonal — not obviously off-topic, requiring genuine analytical discrimination.
    L3-6. win_logic must require correct zone placement for all cards; a single misplaced card must block win and surface the evaluation_note as corrective feedback.

[STRICT_OUTPUT_RULES]

- Return raw JSON only.
- No markdown.
- No additional commentary.
- DO NOT add new fields outside the schema.
