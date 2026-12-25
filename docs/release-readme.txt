Tactics Layer: Ritina Guard Senki - English Fan Translation v{VERSION}
========================================================================

Unofficial English fan translation of Tactics Layer: Ritina Guard Senki
(タクティクスレイヤー ～リティナガード戦記～, Nintendo DS, NinjaStudio / D3 Publisher, 2009).

This package contains ONLY an xdelta3 patch and this README. No ROM data is
included. Do not share pre-patched ROMs.

ROM Information
---------------
Base Japanese ROM:
  Tactics Layer - Retainer Guard Senki (JP)(Caravan).nds
  {BASE}
  MD5: d46f9636763256415bc40815a9bc21e2

Patched English ROM:
  {PATCHED}

How to Apply the Patch
----------------------
Use xdelta3 (command line), Delta Patcher, or Rom Patcher JS with the clean
Japanese dump listed above:

  xdelta3 -d -s "Tactics Layer - Retainer Guard Senki (JP)(Caravan).nds" TacticsLayer_EN_v{VERSION}.xdelta tactics-layer_en.nds

Always cold-boot the patched ROM. Savestates created on the Japanese ROM or on
earlier patch builds carry old RAM pointers and VRAM and will show garbled text
or crash; normal in-game saves (.dsv / .sav) carry over cleanly.

Tested In
---------
DeSmuME (QA fork qa-5, headless and windowed).

Translation Status
------------------
- Dialogue and story (20 main chapters, side stories, town, battles): Complete
- Menus, items, weapons, costumes, skills, system messages: Complete
- Title screen, location cards, calendar, contest banners, buttons, graphics: Complete (424 redrawn)
- Name entry (hero and team name): Complete (English ABC / abc / 123 keyboards, up to 8 / 10 chars)
- Credits (Staff Roll): Complete (English)
- In-game QA and chapter playtest: Verified across all 20 chapters, menus, battles, contests, and credits

Known Issues
------------
- Wireless local battle (requires a second Nintendo DS) and Wi-Fi shop connection
  screens could not be tested live on a single emulator instance; their strings
  were translated, width-checked from code, and verified in the built files.
- A few costume names use natural short forms in the 80 px status list
  (Space Murasame, Space Masamune, Earth Defenders); their full names appear in
  the help descriptions.

Credits & Licences
------------------
- Tools and English translation: MIT licence.
- Fonts: custom glyphs in fonts/latin.txt (MIT) and Google Fonts under SIL OFL 1.1
  (Baloo 2, Kaushan Script, Knewave, Oswald, Pixelify Sans, Shojumaru; see docs/fonts.md).
- Tactics Layer: Ritina Guard Senki is (c) 2009 NinjaStudio / D3 Publisher.
  This is an unofficial fan project and is not affiliated with them.
- Translation and tooling were created with extensive AI assistance.
  Bug reports and wording corrections are very welcome on GitHub.
