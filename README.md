# Tactics Layer: Ritina Guard Senki English translation

Unofficial English fan translation of **Tactics Layer: Ritina Guard Senki** (タクティクスレイヤー ～リティナガード戦記～,
Nintendo DS, NinjaStudio / D3 Publisher, 2009): the source text, graphics, engine patches, and build tools.

This repository holds no game data you can play; you need your own dump of the Japanese game. Do not share pre-patched ROMs.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue / story (20 chapters, side stories, town, battles) | Complete: translated, reviewed, visual-QA verified, and playtested across all 20 chapters |
| Menus, items, weapons, costumes, skills, system messages | Complete: translated, reviewed, proportional font + string pool, visual-QA verified |
| Title screen, logos, location cards, calendar, contest banners, buttons | Complete: all 424 graphics-text elements redrawn in English and verified in-game |
| Name entry (hero & team name) | Complete: English `ABC` / `abc` / `123` keyboards (up to 8 / 10 letters) |
| Credits (Staff Roll) | Complete: English, verified in-game through `FIN` |

## Supported base ROM

- **File:** `Tactics Layer - Retainer Guard Senki (JP)(Caravan).nds` (Japanese release)
- **Size:** `67,108,864` bytes (64 MiB)
- **CRC32:** `4C98813E`
- **MD5:** `d46f9636763256415bc40815a9bc21e2`
- **SHA-1:** `62ce38de1961ce2f15e04002ae7f98879f704d97`

## Patching & playing

Apply the `.xdelta` patch to the clean Japanese dump above using [xdelta3](https://github.com/jmacd/xdelta),
Delta Patcher, or Rom Patcher JS:

```sh
xdelta3 -d -s "Tactics Layer - Retainer Guard Senki (JP)(Caravan).nds" TacticsLayer_EN_v1.0.xdelta tactics-layer_en.nds
```

- **Tested in:** DeSmuME (QA fork `qa-5`).
- **Cold-boot note:** Always cold-boot the patched ROM. Savestates created on the Japanese ROM or an earlier patch build
  carry old RAM pointers and VRAM and will show garbled text or freeze; normal in-game saves (`.dsv` / `.sav`) work cleanly.

## Known issues

- Wireless local battle (requires a second Nintendo DS) and Wi-Fi shop connection screens cannot be entered on a single
  emulator instance; their strings were translated, width-checked from code, and verified in the built files.
- Three long costume names use natural short forms in the 80 px status list (`Space Murasame`, `Space Masamune`,
  `Earth Defenders`); their full names appear in the help text (`docs/decisions.md` D21).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English (22,321 entries in 180 JSON files). |
| `glossary.md` | Binding names, terms and style rules. |
| `asm/`, `fonts/`, `gfx/` | ARM9/overlay hooks, custom proportional Latin glyphs, and redrawn graphics assets. |
| `tools/` | Python build chain: extract, insert, graphics, lint, QA, and release packaging. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `docs/bugs.md` | Playtest coverage and ruled/fixed reports. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |

## Build your own patched ROM

Needs Python 3.12+ and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/tactics-layer-retainer-guard-senki-en
cd tactics-layer-retainer-guard-senki-en
pip install ndspy keystone-engine unicorn capstone pillow pytest
# copy your dump to: rom/Tactics Layer - Retainer Guard Senki (JP)(Caravan).nds
#   (67,108,864 bytes, SHA-1 62ce38de1961ce2f15e04002ae7f98879f704d97; the build refuses any other dump, see rom.sha1)
python -X utf8 tools/build.py                          # -> build/tactics-layer_en.nds
python -X utf8 tools/check.py                          # tests + text lint + box gate + polish list
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Credits & licence

Tools and English translation: MIT. Fonts: custom Latin glyphs in `fonts/latin.txt` (MIT) and Google Fonts under SIL OFL 1.1
(see `docs/fonts.md`). The original Japanese text in `script/` is D3 Publisher's and is included only so the translation can
be checked against it. Tactics Layer: Ritina Guard Senki is (c) 2009 NinjaStudio / D3 Publisher; this project is unofficial
and not affiliated with them. Do not share pre-patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic and Gemini). Corrections are very welcome.
