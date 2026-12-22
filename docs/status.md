# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started. Phase 0 (setup) passed 2026-12-23: `python -X utf8 tools/setup_check.py` exits 0.
- **Done:** Phase 0: repo, build, check, emulator, in-session guard canary blocked. `tools/build.py` still writes the
  original image unchanged (it copies).
- **Next:** phase 1. Known so far:
  - Header: `TACTICSLAYER`, code CT6J, maker G9 (D3 Publisher), 64 MB, used size 0x3FB483C. Title screen: (C)2009
    NinjaStudio, D3 PUBLISHER. Release 28 May 2009, per a 4Gamer news snippet
    (https://www.4gamer.net/games/089/G008965/20090423063/; page not opened).
  - One web search found no earlier English patch; look again (romhacking.net, GBAtemp) before relying on that.
  - Title: タクティクスレイヤー ～リティナガード戦記～. "Tactics Layer: Ritina Guard Senki" (LaunchBox's spelling) is a
    working title; no official English name found yet. レイヤー is also slang for "cosplayer", and the logo reads
    TACTICSLAYER. "Retainer Guard" in the ROM and repo names is not a reading of リティナガード.
  - Cold boot, no save: save-data notice, title (Start), main menu of five items (probably graphics, not checked), then hero name entry (kana
    grid, confirm box). `tools/routes/boot.txt` ends at the name entry. Nothing after it has been seen yet.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocks. Not tried by hand: keyboard input in the emulator window (scripted input
  works). To check: open the DeSmuME.exe under `tools/desmume/`, load the ROM, press Start on the title.
