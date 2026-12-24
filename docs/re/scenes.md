# Scenes, progress data and how the warp works

Measured on the original ROM with `tools/debug/warp.lua`, `state_log.lua`, `flags.py` and the disassembly
(`tools/armdis.py`). Addresses are RAM addresses; ov0-ov2 are the overlays that share 02084380. Verified: `scenes.tsv` relies
on them and `scene_states.py regen` passes. Guesses (seen in a dump, not used by a tool): the order of the options bytes,
the network play records, what the scenarios in the "empty" row are for.

## The two global objects

| Pointer | Object | Notes |
|---|---|---|
| `0207ae9c` | G, progress and party (0x24d3c bytes, constructor `020225d4`) | allocated once at boot, stays at 021a6968 |
| `0207aea0` | M, scene manager | +0 current scene's object, +4 current scene number, +8 next scene (0 = none) |

`0202616c(M, n)` asks for scene n; the factory is `02025d6c`.

| Scene | What | Object size |
|---|---|---|
| 1 | boot logos | |
| 2 | title, load, options, play data (ov2) | 0x1718 |
| 3 | story, town, shops, name entry (ov0) | 0x7380c |
| 4 | party, bag, team name | 0x3b2ec |
| 5 | battle (ov1) | 0x1c558 |
| 6 | contest | 0xef50 |
| 9 | staff roll | 0x1c7d4 |
| 10 | wireless battle: black without a second console, so no scene in the list | |

## G, progress and party

| Offset | Field |
|---|---|
| +0x18 | CRC-32 table (saves) |
| +0x418 | 256 one-byte variables; get `02022e54`, set `02022e48` |
| +0x518 | u32 scenario number (`scenario%03d.dat`) |
| +0x51c, +0x51e | u8 stage, u16 contest (1-29; 0 hangs) |
| +0x524... | master tables read from the data files: weapons 0xc8 each, armour at 0x540c (0xc4), items 0x11438 (0xbc), skills 0x139ac (0xd0), cloth 0x1d40c (0xa2). Loaded at boot, so changed names need a cold boot |
| +0x200fa, +0x2010f | hero name, team name: 21 bytes each |
| +0x20124 | u32 money, at most 99,999,999 |
| +0x20128 | bag: 0x299 pairs of bytes (owned, equipped): 101 weapons, 251 armour, 51 items, 190 skills, 72 cloth |
| +0x20658 | 21 characters, 0x194 each: name +0x10, EXP +0xb6, HP +0xd4, MP +0xd6, max HP +0xf4, max MP +0xf6, equipment u16 x 14 from +0x15a (6-9 skills, 10-13 items) |
| +0x2277c | 21 "joined" flags |
| +0x23f45 | options: message speed, music, effects, voice, direction |
| +0x23f54, f58, f5c | parameters for the next scene (f58: the story scene's mode) |
| +0x2419c | network play records, 23 x 0x3c |
| +0x24c94, 24cc2, 24d09 | play data seen: 46 units, 71 costumes, 51 events |

`G - 0x64` counts accepted menu actions, 0-9 and round. `flags.py` uses it only to tell look-alike screens apart.

## Story scene (3)

- +0x53aa4 mode (dispatch `020b4a50`): 0, 4, 5, 6 town map; 1, 2 to the party scene; 3 to a contest; 7 save; 8 load;
  9 options; 10, 11 dialogue; 12 leaves to the town.
- +0x47a7c the open window's object. +0x736f8 the script object.
- Script object: +8 event count, +0xc event pointers (64), +0x10c running event (-1 none), +0x114 queue of 32 events.
- Event: +4 trigger type (0 = the start event), +0x10 command count, +0x14 list of command objects, +0x18 next index.
- Message object (class `0206de80`): three 64-byte lines at +4, +0x44, +0x84. Choice object (class `0206d900`): five u16
  targets at +0x144, each a command number.
- Runner `02027944`, loader `02027ae0`, "go to scenario n" `02055d9c`.
- `0b`: if variable equals value, go to command (u8, u8, u8, u16 BE). `0e` sets a variable. `07` goes to a scenario, `08` to an event.
- **Set-up events jump.** In a new game event 0 of 52-66 goes on to scenario 72 while variable 1 is 0, and 72 goes on to 67
  while variables 157 and 116 are 0. All inside the loader, before any script can step in. The warp sets those three
  variables for `story_NNN_EE`. Variable 0 = 102 makes scenario 0 ask "skip chapter 1?" in place of the name entry.
- Shop stock (`shopdata.dat`): 403 records of 4 bytes: "on sale from" for three shops, compared with variable 118 (0xff =
  never), then the number of a variable that must be nonzero (0, 190, 191, 200-233). `118=21,0=1,190=1,191=1` fills the shelves.

| Scenarios | What |
|---|---|
| 0 | new game: name entry; the "skip chapter 1?" question |
| 1-20 | main chapters: day card, place card, dialogue |
| 21-34 | side stories |
| 35-38, 50, 52-66 | town set-ups and their place events |
| 39-49, 51 | empty or near empty |
| 67 | the town; variables 130-143 open its 14 places (line of `posdata`: 1 open, 3 event). 136 (Electric Town) and 142 (Dojo) start closed |
| 68, 69 | chapter hubs |
| 70 | delivery man, called from the town: no scene of its own |
| 72-119 | free-time events |
| 120-193 | battle scripts, loaded by the battle scene only (in the story scene they hang) |

## Battle (5)

- +0x2dc script pointer; +0x2970 state (0x0e free cursor, 0x13 lost, 0x16 won, 0x1d options); +0x9878 unit table, 0x280
  per unit: a pointer to a character record, +0x40 is 1 on the player's side.
- Stage S loads scenario 120 + 2S for S = 0-29; 30-34 load 180, then 182, 184, 186, 188, 190 for 35-39, and 192 for the free maps
  40-71 (checked by loading all 72). The odd scenarios 121-193 are the after-victory scenes.

## Contest (6)

+0x660 phase (0 pick an entrant, 1 opening, 9 judging). Rivals and judges are drawn at random from the clock, so a flag must
hold in several runs.

## Save

8 KB EEPROM: "TACTICSLAYER-----20081222-----SIG", options at 0x20, CRC at 0x28, then slots of 0x8e0 bytes, fields packed
into bits. DeSmuME adds a 0x7a-byte footer (8,314 bytes in all). A blank save must be 0x2000 bytes of 0xff: at 256 KB
the game reads its own save back as "no data".

`tools/debug/save.py` therefore edits the running game and lets the game save, so the packing and the CRC are always right.

## The warp

1. At the title, press Start and A: the game sets up a new game itself (hero, starting party, variables).
2. When M+8 becomes 3 (story), write the party, variables, scenario, stage or contest into G, and M+8 if another scene is wanted.
3. When that scene runs: for a story event, set the running event and index and mode 10; then play the scene's key presses.

Proof that a scene was reached: `scenes.tsv` has one byte per scene, `proofs.lua` up to five words that together no other
menu scene has. One pair is left over: `fight_skills` and `fight_items` share all of them (no field says which list is open),
so look at their proof shots. `warp.lua` logs SCENE_OK only while all hold, no scene change is pending and, for story events, the
right event runs. `flags.py` finds these words again if the scenes change.
