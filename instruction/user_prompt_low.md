[GAME_TYPE_RULE]
Low → match_and_place

[ATURAN_UMUM]

- Tipe konten harus valid: text|latex
- Semua item harus unik dan berbeda dari distractor
- Semua string harus di-escape JSON dengan benar
- Distractor: masuk akal tetapi salah secara faktual; WAJIB memiliki field explanation
- Item & distractor berupa istilah; slot berupa definisi/deskripsi

---

[SKEMA_MATCH_AND_PLACE]
{"text_size":"","template_description":"","items":[{"id":"","content":{"type":"","content":""},"slot_target":"","explanation":""}],"slots":[{"id":"","label":""}],"item_distractors":[{"id":"","type":"","content":"","explanation":""}]}

[ATURAN_MATCH_AND_PLACE]

1. Setiap pasangan item-slot HARUS berupa istilah-definisi.
2. slot_target setiap item harus merujuk slot.id yang valid dan sesuai; tidak ada dua item dengan slot_target sama.
3. item_distractors: ID berbeda dari item dan slot.
4. Total item: 3–7 | slot == item | item_distractors: 0–3 dan <= total item
