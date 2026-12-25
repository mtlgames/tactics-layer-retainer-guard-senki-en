# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D8 come from the owner's standing answers in the harness prompt (2026-12-23), except D4.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-23 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first). |
| D2 | 2026-12-23 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. |
| D3 | 2026-12-23 | Credits | stay Japanese, translate | English. |
| D4 | 2026-12-23 | Abbreviations | engine work first (default), abbreviate | Skill default, not asked: full names and terms, engine work before shortening. |
| D5 | 2026-12-23 | Graphics text left in Japanese | none (default), list | Translate all of it (titles, menus, banners, cards). The original Japanese logo stays only if it has no official English version. |
| D6 | 2026-12-23 | Specs and plans | need approval, pre-approved | Pre-approved: go through every checkpoint without asking. Never run `gh release create` or change the repo's visibility; the run ends at a built and verified release zip. |
| D7 | 2026-12-23 | Existing saves or savestates | list | None provided; build the debug tool as usual. |
| D8 | 2026-12-23 | Review agent | `agent[:model[:effort]]` | `claude:claude-opus-5-6:high`. |
| D9 | 2026-12-23 | リティナ in game text | Litina, Ritina | Litina, applied from D2, not asked: the game's own location cards say "Litina Shell". The repo and README title still say Ritina; asked in `docs/status.md`. |
| D10 | 2026-12-24 | English lettering | proportional, half-width 6 px, full-width | Proportional, from the game's own fonts with new widths (applied from D4, not asked): about 36 letters a line where 6 px cells give 32. |
| D11 | 2026-12-24 | Names longer than their field or plate | abbreviate, bigger records, string pool | String pool for fields, plates drawn as one strip and in small letters when too long (applied from D4, not asked). |
| D12 | 2026-12-24 | Developer's labels in `stage`, `characterdata`, `objectdata` | translate, leave out | Left out: never drawn (`docs/re/tables.md`). |
| D13 | 2026-12-24 | Long vowels in names | Yuu, Ouma, Sougetsu; Yu, Oma, Sogetsu | Short (applied from D2, not asked): "Hepburn without macrons" drops the mark and writes one vowel. |
| D14 | 2026-12-24 | Names with no reading in the game (神音, 真時) and coined names (ルーミ, ルネ, オウマ) | several | Kamine, Matoki, Lumi, Renee, Oma (not asked; `glossary.md` has the reasons). |
| D15 | 2026-12-24 | The English on the game's location cards ("Drill Martial Art Hill", "Silence Swamp") | keep, reword | Reworded where it is no natural English, kept where it is ("Gale Canyon", "Eternal Plain"). Dialogue, lists and redrawn cards share one name (not asked). |
| D16 | 2026-12-24 | Place and contest names too wide for the 96 px lists | cut, second name, smaller font | A shorter name for the whole game where possible (Warrior Wood, Ascension Corridor), else a natural short form in the list only (Miko Contest, Academy Rooftop) (not asked). |
| D17 | 2026-12-24 | Title logo | keep Japanese, redraw | "Litina Guard Senki" under the game's own TACTICSLAYER, without the kana reading above it (standing answer: a logo stays only when there is no official English; the lettering is a subtitle, D9 for the spelling; not asked). |
| D18 | 2026-12-24 | Calendar, battle shouts | several | SUN to SAT; WAH, SLAP, WHAP (not asked). |
| D19 | 2026-12-24 | Contest 17 logo, lettered over a revealing drawing | redraw the picture, name plate | An opaque name plate over the old lettering; nothing of the drawing is redrawn (not asked). |
| D20 | 2026-12-24 | 宇宙騎士ムラサメ, 宇宙武者マサムネ, 地球防衛軍 as costume names (80 px) | cut, smaller letters | Space Murasame, Space Masamune, Earth Defenders for now; the help lines have the full names. Small letters for the full ones are listed for phase 7 (not asked). Settled by D21. |
| D21 | 2026-12-24 | The same three names, full in narrow letters | letters 3 px wide, short names | The short names stay. In 3 px letters "Space Samurai Masamune" still needs 87 px of 80, and the pair would no longer match; the help lines have the full names (not asked). |
| D22 | 2026-12-25 | Units named in a stage's goal ("Defeat ガラーシャ") | leave, translate | The names in the stage files are drawn there, so they are translated (`stage_*_goal_*`), as in the glossary (not asked). |
| D23 | 2026-12-25 | A percent sign in dialogue | "percent", full-width ％ | Full-width ％, as in the original: the game reads a half-width one as a printf code (not asked). |
| D24 | 2026-12-25 | Party menu words in full | shorter words, wider box | The box is 16 px wider and the words stay whole: Team Name, Unit Number, Manual Sort (not asked). |
| D25 | 2026-12-25 | The kana over the title logo (タクティクスレイヤー, its reading) | drop, English | "TACTICS LAYER" in the same place and colour (not asked). |
| D26 | 2026-12-25 | Buttons shown at three quarters of their size: 準備, 戦闘開始 | Get Ready and Start Battle with broken letters, shorter words | Set Up, Start Fight: every letter keeps its strokes at both sizes (not asked). |
| D27 | 2026-12-25 | Names wider than their plate | cut, thin letters | Bold narrow letters first, thin ones only for the longest (not asked). |
| D28 | 2026-12-25 | The skill ウサびーむ | Usabeam, Bunny Beam | Bunny Beam: the pun is a rabbit's beam, and it fits the list (not asked). |
| D29 | 2026-12-25 | Job class ＯＬ | keep "OL", Office Lady | Office Lady: English readers do not know the abbreviation (not asked). |
| D30 | 2026-12-25 | Contest button 出場 | Go On Stage, Join, Enter | Enter: every letter keeps its bars at three quarters of the size, and the judge asks "Why did you enter this contest?" (not asked). |
| D31 | 2026-12-25 | 住宅街 on the town map | Residential Area in thin letters, Residential in bold | Residential on the map, like the other one-word labels; Residential Area on the plate and card (not asked). |
| D32 | 2026-12-25 | Map name 平坂学園-屋上 | Hirasaka Academy Rooftop, Hirasaka Academy - Roof, Academy Rooftop | Academy Rooftop: the full name touches the border of the page of a suspended battle (not asked). |
| D33 | 2026-12-25 | Town prompt 移動する場所を選択してください | Select a place to go, Select a destination | Select a destination: the small font has no room for the tails of p and g, so "place to go" read "Place to 90" (not asked). |
| D34 | 2026-12-25 | Publishing v1.0 | publish, wait | Publish, said by the user after a human QA session with no reports: repo public and GitHub release v1.0, as for the sibling games. The title stays "Ritina Guard Senki" until the user answers the question in `docs/status.md`. |
