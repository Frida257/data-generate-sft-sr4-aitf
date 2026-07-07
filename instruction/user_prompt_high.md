[GAME_TYPE_RULE]
Pilih HANYA SATU jenis game berdasarkan sifat subbab.

- step_by_step_simulator → prosedur/langkah berurutan yang dieksekusi bertahap → keyword: "langkah", "prosedur", "cara", "tahapan pelaksanaan"
- error_correction_challenge → konsep/rumus/prosedur yang rentan disalahpahami → keyword: "kesalahan umum", "miskonsepsi", "sering keliru", "rumus"
- drag_and_build → komponen/bagian yang membentuk satu struktur atau produk utuh → keyword: "bagian", "komponen", "struktur", "susunan", "terdiri dari"
- evidence_board → klaim/argumen yang dapat dinilai dengan bukti → keyword: "argumen", "bukti", "pendapat", "klaim", "fakta vs opini"

[ATURAN_UMUM]

- Tipe konten harus valid: text|latex
- Semua item harus unik dan berbeda dari pengecoh
- Semua string harus di-escape JSON dengan benar
- Item & distractor WAJIB memiliki explanation
- Distractor: masuk akal tetapi salah secara faktual
- HARUS merepresentasikan struktur autentik konsep/prosedur dunia nyata yang memandu pemikiran logis

---

[SKEMA_STEP_BY_STEP_SIMULATOR]
{"text_size":"","template_description":"","stages":[{"stage_id":"","stage_order":1,"stage_label":"","instruction":"","slots":[{"id":"","label":""}],"items":[{"id":"","content":{"type":"","content":""},"slot_target":"","explanation":""}],"stage_distractors":[{"id":"","type":"","content":"","explanation":""}]}]}

[ATURAN_STEP_BY_STEP_SIMULATOR]

1. stage_order: unik, mulai dari 1, tanpa celah. Setiap stage terkunci sampai stage sebelumnya selesai.
2. slot_target setiap item harus merujuk slot.id dalam stage YANG SAMA.
3. stage_distractors: ID berbeda dari item dan slot dalam stage yang sama.
4. Total stage: 2–3 | item per stage: 1–4 | slot per stage == item per stage | stage_distractors per stage: 0–2

---

[SKEMA_ERROR_CORRECTION_CHALLENGE]
{"text_size":"","template_description":"","worked_solution":[{"id":"","content":{"type":"","content":""},"is_error":false},{"id":"","content":{"type":"","content":""},"is_error":true,"correction_target":"ID_DI_CORRECTION_BANK"}],"correction_bank":[{"id":"","content":{"type":"","content":""},"explanation":""}],"correction_distractors":[{"id":"","type":"","content":"","explanation":""}]}

[ATURAN_ERROR_CORRECTION_CHALLENGE]

1. is_error:true → wajib correction_target yang merujuk tepat satu ID valid di correction_bank.
2. is_error:false → TIDAK BOLEH ada field correction_target.
3. jumlah correction_bank == jumlah is_error:true; correction_distractors: ID berbeda dari worked_solution dan correction_bank.
4. JEBAKAN: verifikasi setiap correction_target benar-benar ada di correction_bank sebelum output.
5. Total worked_solution: 4–8 | is_error:true >= 2 | correction_distractors: 0–2

---

[SKEMA_DRAG_AND_BUILD]
{"text_size":"","template_description":"","target_template":{"slots":[{"id":"","label":"","position_index":""}]},"components":[{"id":"","content":{"type":"","content":""},"slot_target":"","explanation":""}],"component_distractors":[{"id":"","type":"","content":"","explanation":""}]}

[ATURAN_DRAG_AND_BUILD]

1. Setiap komponen: slot_target valid; setiap slot hanya dirujuk tepat 1 komponen.
2. position_index: nomor urut slot dalam output akhir yang dirakit.
3. JEBAKAN: Isi setiap component WAJIB berupa bagian/elemen nyata dari produk akhir (bukan istilah atau definisi).
4. Total komponen: 3–6 | slot == komponen | component_distractors: 0–2

---

[SKEMA_EVIDENCE_BOARD]
{"text_size":"","template_description":"","central_claim":{"id":"","content":{"type":"","content":""}},"zones":[{"id":"zone_support","label":"Mendukung"},{"id":"zone_contradict","label":"Membantah"},{"id":"zone_irrelevant","label":"Tidak Relevan"}],"evidence_cards":[{"id":"","content":{"type":"","content":""},"correct_zone":"zone_support","explanation":""}]}

[ATURAN_EVIDENCE_BOARD]

1. Zona TETAP — jangan ubah id/label: zone_support | zone_contradict | zone_irrelevant.
2. central_claim harus berupa pernyataan yang jelas dan dapat difalsifikasi.
3. Setiap zona ≥ 1 kartu; tidak ada zona > 50% total kartu.
4. JEBAKAN: rencanakan distribusi kartu per zona SEBELUM menulis (misal 3-3-2 atau 3-2-3).
5. Tidak ada distractor — semua kartu harus ditempatkan dengan benar.
6. Total evidence_cards: 6–12
