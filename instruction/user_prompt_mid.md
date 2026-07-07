[GAME_TYPE_RULE]
Pilih HANYA SATU jenis game berdasarkan sifat subbab.

- concept_map_assembler → konsep-konsep saling berrelasi membentuk jaringan makna → keyword: "konsep", "pengertian", "hubungan antar", "jaringan"
- comparison_matrix → membandingkan 2+ objek berdasarkan beberapa aspek/kriteria → keyword: "jenis", "macam", "perbedaan", "persamaan", "ciri"
- cause_and_effect_chain → urutan proses, sejarah, atau rantai sebab-akibat → keyword: "proses", "tahap", "akibat", "dampak", "kronologi"

[ATURAN_UMUM]

- Tipe konten harus valid: text|latex
- Semua item harus unik dan berbeda dari pengecoh
- Semua string harus di-escape JSON dengan benar
- Item & distractor WAJIB memiliki explanation
- Distractor: masuk akal tetapi salah secara faktual dalam konteks tersebut

---

[SKEMA_CONCEPT_MAP_ASSEMBLER]
{"text_size":"","template_description":"","nodes":[{"id":"","label":"","type":"concept"}],"correct_edges":[{"id":"","from":"","to":"","label":"","explanation":""}],"edge_label_distractors":[{"label":"","explanation":""}]}

[ATURAN_CONCEPT_MAP_ASSEMBLER]

1. Semua ID node di correct_edges (from/to) harus ada di array nodes.
2. Label edge harus berarah (contoh: "menyebabkan", "menghasilkan", "terdiri dari").
3. Tidak boleh ada self-loop (from ≠ to) atau edge duplikat (pasangan from-to unik).
4. edge_label_distractors: label hubungan yang masuk akal tetapi salah dari domain yang sama.
5. Total nodes: 3–6 | correct_edges: 2–8 | edge_label_distractors: 0–2

---

[SKEMA_COMPARISON_MATRIX]
{"text_size":"","template_description":"","rows":[{"id":"","label":""}],"columns":[{"id":"","label":""}],"descriptor_tiles":[{"id":"","content":{"type":"","content":""},"target_row":"","target_col":"","explanation":""}],"tile_distractors":[{"id":"","type":"","content":"","explanation":""}]}

[ATURAN_COMPARISON_MATRIX]

1. Setiap tile: target_row dan target_col harus valid; setiap pasangan (target_row, target_col) unik — satu tile per sel.
2. Total descriptor_tiles == baris × kolom (wajib tepat).
3. Pengecoh: ID berbeda dari tiles, baris, dan kolom.
4. Total baris: 2–3 | kolom: 2–3 | tiles: 4–9 | tile_distractors: 0–2

---

[SKEMA_CAUSE_AND_EFFECT_CHAIN]
{"text_size":"","template_description":"","chain_nodes":[{"id":"","content":{"type":"","content":""},"correct_order":1,"explanation":""}],"arrow_labels":[{"id":"","from_order":1,"to_order":2,"label":""}],"node_distractors":[{"id":"","content":{"type":"","content":""},"explanation":""}]}

[ATURAN_CAUSE_AND_EFFECT_CHAIN]

1. correct_order: bilangan bulat unik mulai dari 1, tanpa celah.
2. Setiap arrow: from_order dan to_order harus valid; to_order == from_order + 1 (linear saja).
3. node_distractors: kejadian/kondisi yang masuk akal tetapi tidak termasuk dalam rantai.
4. JEBAKAN: Sebelum menulis arrow_labels, tulis ulang semua correct_order dari chain_nodes secara berurutan (1, 2, 3, ...) lalu pastikan setiap arrow hanya menghubungkan N → N+1. Dilarang melompati angka (misal 1→3) atau membalik arah (misal 5→2)
5. Total chain_nodes: 3–7 | arrow_labels == chain_nodes − 1 | node_distractors: 0–2
