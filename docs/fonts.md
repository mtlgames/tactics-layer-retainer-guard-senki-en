# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| fonts/latin.txt | drawn for this project | MIT, same as repo | yes | letters of Font12 and Font10 that the game's own did not do well, signs of the name plates | - |

All other letters are the game's own glyphs (`font/Font12.NFTR`, `font/Font10.NFTR`, `gra/font/name/`) with new widths, made
from the player's ROM by `tools/nftr.py` and `tools/engine.py`.
