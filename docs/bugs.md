# Bugs

Tick `- [x] (fixed in <build>)` once re-checked from the cited state, or `- [x] (ruled: ...)` when verified against the original ROM.

Playtest coverage on release candidate `tactics-layer_en.nds` (sha1 `436d50d7ad20`, 2026-12-25): 300 `play.py` steps across 28 sessions covering cold boot, Title, Options, Name Entry (custom hero name `Alex`), Prologue, all 20 main chapters (`ch01`–`ch20`), Battle 1 & Chapter 16/19 battles, Chapter 13 date choices, Town/Shops (Gamerssu & Nogawa Laundry), Save/Load roundtrip, Party/Equip/Bag/Sort/Team Name roundtrip (`Ace`)/Farewell, Contest (full Spring Breeze run), Side Stories A (21) & B (27), Stress-Save Continue (`WWWWWWWW` / `WWWWWWWWWW`), and full Staff Roll / Credits through `FIN` and clear-data save prompt. 25 of 28 sessions reported 0 issues; the 3 items below were verified against the original Japanese ROM.

## 2026-12-25 playtest - tactics-layer_en.nds sha1 436d50d7ad20
Evidence: `work/playtest/cold_ch01-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (ruled: original game behaviour — `bg/eisuu_small` in the Japanese ROM draws lowercase `y` with the uppercase `Y` glyph in `u v w x Y z`; `tools/letter.py` reuses the game's original tiles verbatim, verified in `work/gfx/art/bg/eisuu_small.png`) step 0008 - text - Name entry (`abc` lowercase keyboard page) - lowercase `y` key displays the full cap-height uppercase `Y` glyph (identical to the `ABC` page) in the lowercase row - `u v w x Y z`

## 2026-12-25 playtest - tactics-layer_en.nds sha1 436d50d7ad20
Evidence: `work/playtest/town-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (ruled: original game behaviour — `town/Sprite_Town` cell 6 in the Japanese ROM is `病院` ("Hospital") while `common/Subtitle` cell 133 is `瀬山クリニック` ("Seyama Clinic") and `Playdata_Chara_005_desc` also calls it `瀬山病院`) step 0001 - wording - town map - Map pin label says "Hospital" for Seyama Clinic (which describes itself as a small clinic, while Hirasaka General Hospital is a separate place in the glossary) - "Hospital" / "Seyama Clinic"

## 2026-12-25 playtest - tactics-layer_en.nds sha1 436d50d7ad20
Evidence: `work/playtest/party-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (ruled: original game behaviour — `common/Common_Hensei` 216–217 is `お別れ` ("Farewell") while `msgDialog_001` is literally `ユニットを削除しますか？` ("Delete this unit?")) step 0023 - wording - party dismiss prompt - Party menu calls this option "Farewell", but the confirmation prompt says "Delete this unit?", which sounds mechanical for dismissing a human teammate - "Farewell" / "Delete this unit?"
