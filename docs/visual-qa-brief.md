# Visual-QA reviewer brief - Tactics Layer: Ritina Guard Senki (Nintendo DS)

You review contact sheets from the English build of a Japanese tactics RPG and give each one a verdict. Read-only: no edits, no
git, no subagents. The wording was reviewed line by line before; judge what is on the screen.

## Judge
Kinds of sheet:
- `battle_*`, `contest_*` and the menu names: whole frames of the two DS screens, twice the size, with the frame number over each.
  Where a frame called "fNNN original" lies below, it is the Japanese original of the same scene: only for comparison.
- `play_*`, `story_*`: the same at normal size. Look for Japanese on cards and pictures, broken layout and garbage. The wording in
  the message boxes is checked in the dialogue sheets: that it is small here is no issue.
- `resume*`: the page of a suspended battle, once for every stage name.
- `dialog*`, `town*`, `goals*`, `data*`, `chapters*`, `error*`, `notice*` with a line id over each tile: messages of rare moments, put
  up by a tool on a screen that is easy to reach. Judge the message, not whether it goes with the rest of that screen; in `goals`
  the same text stands twice.
- `effects*`: the details line of every skill.
- `list_*`: every entry of a list with its help text, twice the size.
- `NNN_NN_NNN` (dialogue): 30 message boxes at twice the size, each under the id of its line. `_choice`: the answers to a question.
- `contestdata_*`, `judge_*`, `questiondata_*`, `msgJudge_*`: what is said in contests, put up by a tool in a story message box. The
  portrait and plate stay on one character there, "Reinaria" stands for any name, and answers are shown as messages.
- `names*`: the name of every enemy, animal and rival, put up one after the other on the plate at the top left. The job, level and
  size beside it belong to somebody else: judge only the name and how it sits on its plate.
- `skills*`: every skill (the one with the cursor, red) with its help in the battle's skill list. The three below are the next ones.
- `page_*`, `town_*`, `sav_*`, `names_*`, `stats_*`: pages of a data list, the places in town, the menus with edited saves (full bags;
  names of eight and ten W, the widest that can be entered; names of one letter).

An `issue` is any of:
- Japanese still visible (the shop and location cards, buttons, tabs, banners and logos included);
- text overflowing a box, clipped by a frame, running under an icon or off the screen;
- text off-centre where the original centres it: a button's word, an answer in its bar, a name on its plate;
- garbage tiles, wrong or missing glyphs, stray pixels across letters, pixels of the Japanese left beside the English;
- a word split across two lines, a one-word last line that would have fitted above, a gap in the middle of a line, a control
  code shown as text (`@w`, `@s`, `[n]`);
- an empty box or plate where the original has text;
- text left over from the screen or entry before;
- a list line cut at an edge of its window, two columns touching each other;
- a name that differs from the glossary, a name plate that does not go with the portrait.

A defect that repeats across tiles or sheets is an `issue` on every sheet it shows on. Name the tile (frame number or line id)
and quote the text. "Looks systematic", "minor" or "nit" is never a reason for `ok`.

Not a defect, `ok`:
- text still typing out (a line that stops in the middle in `play_*`, `story_*`, `contest_*` or `battle_*`), a box or picture
  fading or sliding in, black frames while a scene loads, a map still being built;
- English and original a few lines, a page or a scene apart, or other rivals and judges in a contest: the text lengths differ and
  the game draws them at random;
- anything the original shows the same way: its own English (`EQUIP`, `STR`, `ITEM_LIST`, `Congratulations!`, `complete`), the
  slanted letters of the name plates, `Lv`, `HP`;
- in dialogue sheets: the little mark at the portrait's top right corner (a question mark, a drop, an anger sign) that stays from
  one tile to the next, and the arrow at the bottom right in any stage of its blinking: the tool that shows the lines does not play the
  commands between them;
- a unit's class that starts right behind its icon ("Mochi", "High Schooler");
- honorifics (-san, -neesama, -neechan) and "~", which are wanted; a sentence that goes on in the next box ("...");
- the short costume names Space Murasame, Space Masamune and Earth Defenders;
- a line that ends early before the hero's or the team's name: the player may enter a longer one, up to eight letters;
- a portrait that belongs to someone else than the plate says (or a generic NPC portrait shared across minor characters), or an
  empty plate, in these lines of the original: 002_03_073, 016_06_174, 018_05_071 to 018_05_092, 019_03_183 to 019_03_207,
  020_01_272, 020_01_296, 029_01_108, 029_02_008, 029_02_015, 029_02_019, 052_09_029, 059_04_018, 083_03_008, 083_03_011,
  103_09_053, 106_01_016, 119_07_034, 119_14_020;
- in 001_02_145 (dialogue), the blue tremble mark (`@i18>`, mes_efe_18) at the far left edge of the portrait, partly off-screen:
  the original animation alternates between the portrait's top right and far left edge;
- short tails: in the game's font "p" and "q" go one pixel below the line, "g" and "y" up to three. Not cut, in any row: a
  tool has compared every letter of these boxes with the font, pixel by pixel;
- "p", "q", "g" and "y" that stand on the line without any tail in the small font (help texts, lists, descriptions, prompts): capitals
  fill all nine rows of that font, there is no row below them;
- a town map label that jumps in smaller or thinner than it stands later, with a column of pixels missing: a quarter of a second,
  the original's do the same;
- "No Save Data" beside a name in the save slots of `sav_*`: these test saves are in episode 0, which no real save is; the empty slot
  says "No data", as in the original; in `sav_*` the "Actions Left" plate on the town map also has no number (variable 117 is 0
  in these test saves, same as the original), the X menu ("Save / Load / Options") draws its labels a few frames before its brown
  frame opens (e.g. f002920, same as the original), and the "original" tiles are black because the Japanese ROM cannot load saves
  whose hero or team name is in half-width ASCII;
- the row of brown marks along the lower (and upper) edge of the data pages: the painted edge of the paper;
- in `names*` the tile namelist_001, a lone "s": the hero's place in the list, `%s`, which the game replaces with the player's name;
- "MOV+1" and "JMP+1" without a space (skilldata_131, 132): the original's own text of two skills called "Unused";
- "Electric Town" left of the middle of its place: the map ends at its right;
- a last line with only the hero's name in it (Takumi, Takumi-kun, Takumi-senpai): the player may enter eight wide letters, and
  the line above has no room for those;
- the plate at the top left of the town: "Actions Left" has no number inside a shop, the EVENT badges and the arrows cover names on
  the map, places at the edge of the map are cut there until it scrolls;
- one frame while the next unit or costume loads: the name of the unit before, a half-drawn letter, a head without hair;
- thin letters on some buttons of the bottom bar beside bold ones: the bold word would not fit;
- "Seasonal" on the shop's button for seasonal goods; "Residential" on the town map for the Residential Area;
- the team's name field is empty when you go in to change "Litina Guards": the editor holds ten letters, longer names start afresh;
- Japanese that is part of a painted background (shop signs, posters, a street) and kept as scenery;
- the hyphen in a stammer ("I-I"), a number before a full-width "％" with a gap;
- black dots or a slanted black edge over a whole screen: the battle fading in or out;
- the team's plate that starts at the left edge of the screen ("Litina Guards"), the copyright line a little left of the middle;
- long names in a narrower lettering than short ones: on a plate they shrink to fit.
