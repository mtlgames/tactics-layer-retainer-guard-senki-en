# Tactics Layer: Ritina Guard Senki English translation

Unofficial English fan translation of **Tactics Layer: Ritina Guard Senki** (タクティクスレイヤー ～リティナガード戦記～,
Nintendo DS, D3 Publisher, 2009): the source text and tools that build the patch.

**Work in progress:** there is no patch to download yet. This repository holds no game data you can play; you need your
own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue / story | Translated and reviewed; not tested in the game yet |
| Menus, items, skills, system messages | Translated and reviewed; not tested in the game yet |
| Title screen, logos, graphics with text | Redrawn; not tested in the game yet |
| Name entry | Done: English keyboards |
| Credits | Translated; not tested in the game yet |

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English (added when the text is extracted). |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/tactics-layer-retainer-guard-senki-en
cd tactics-layer-retainer-guard-senki-en
# copy your dump to: rom/Tactics Layer - Retainer Guard Senki (JP)(Caravan).nds
#   (67108864 bytes, SHA-1 62ce38de1961ce2f15e04002ae7f98879f704d97; the build refuses any other dump, see rom.sha1)
python -X utf8 tools/build.py                          # -> build/tactics-layer_en.nds
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is D3 Publisher's and is included only so
the translation can be checked against it. Tactics Layer: Ritina Guard Senki is (c) 2009 NinjaStudio / D3 Publisher;
this project is not affiliated with them. Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
