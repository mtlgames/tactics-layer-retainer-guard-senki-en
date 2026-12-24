# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| fonts/latin.txt | drawn for this project | MIT, same as repo | yes | letters of Font12 and Font10 that the game's own did not do well, signs of the name plates | - |
| fonts/ofl/Baloo2.ttf | Google Fonts, github.com/google/fonts | OFL 1.1 (`Baloo2-OFL.txt`) | yes, as pixels in pictures | location cards, calendar, shouts, title subtitle, contest 21 | - |
| fonts/ofl/Bangers.ttf | Google Fonts | OFL 1.1 (`Bangers-OFL.txt`) | yes | not used so far | - |
| fonts/ofl/Bungee.ttf | Google Fonts | OFL 1.1 (`Bungee-OFL.txt`) | yes | not used so far | - |
| fonts/ofl/KaushanScript.ttf | Google Fonts | OFL 1.1 (`KaushanScript-OFL.txt`) | yes | contest logos 12, 18, 20 | - |
| fonts/ofl/Knewave.ttf | Google Fonts | OFL 1.1 (`Knewave-OFL.txt`) | yes | most contest logos | - |
| fonts/ofl/Oswald.ttf | Google Fonts | OFL 1.1 (`Oswald-OFL.txt`) | yes | contest logos 13, 19 | - |
| fonts/ofl/PixelifySans.ttf | Google Fonts | OFL 1.1 (`PixelifySans-OFL.txt`) | yes | contest logo 11 | - |
| fonts/ofl/Shojumaru.ttf | Google Fonts | OFL 1.1 (`Shojumaru-OFL.txt`) | yes | contest logos 4, 15 | - |

The fonts of `fonts/ofl/` are read only by `tools/letter.py`, which draws the pictures of `gfx/art/`; the build takes the pictures.

All other letters are the game's own glyphs (`font/Font12.NFTR`, `font/Font10.NFTR`, `gra/font/name/`) with new widths, made
from the player's ROM by `tools/nftr.py` and `tools/engine.py`.
