# Glossary - Tactics Layer: Ritina Guard Senki

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.
`tools/batches.py check` reads the tables: JP forms and allowed English forms are separated by " / ", the first English form
is the default.

## Rulings (from the owner's standing answers; options and reasons in docs/decisions.md)
- Honorifics: kept, hyphenated (-san, -chan, -kun, -sama, -senpai, -sensei). Name order: Western (given name first).
- Romanisation source: official English names where they exist, else an earlier fan patch, else Hepburn without macrons
  (D13: ou and uu shorten too: Yu, Oma, Oka, Sogetsu, Kyosuke, Kamijo).
- Credits: English.
- Abbreviations: full names and terms everywhere, prefer engine changes over shortening.

## Style rules
- American spelling. Plain ASCII: straight quotes, `...`, `--`.
- Punctuation map: 「」 -> "...", 『』 -> '...' for titles and coined names (quotes only where the line needs them), ・・・ and … -> ...,
  a silent line of its own (…………) -> `......`,
  ！？ -> !?, ～ at a word's end -> a stretched word or `~`, （ ） around a whole line (a thought) -> ( ).
- Family forms kept as suffixes: 姉 -> -nee, 姉ちゃん -> -neechan, 姉さま -> -neesama. Alone they become English: お姉ちゃん "big sis".
- Personality stats are the game's own English: SEXY, CUTE, WICKED, HEALTH.

## Characters
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| リサ | Lisa | | F. Full: Lisa Kamine; true name Litina Salas F. Rune | Risa |
| 神音 | Kamine | | reading not given anywhere; ours | Kanon |
| 由宇 / ユウ | Yu | | F. Yu Saeki | Yuu, Yui |
| 由宇姉 | Yu-nee | | the hero to Yu | Yuu-nee |
| 由宇姉さま | Yu-neesama | | Eriko to Yu | |
| 宇姉ちゃん | U-neechan | | Lisa's clipped name for Yu | |
| 佐伯 | Saeki | | | |
| エリコ | Eriko | | F. Eriko Sawada | Erico |
| エリリン | Eririn | | Lisa's name for Eriko | |
| 沢田 | Sawada | | | |
| 結花 / ユカ | Yuka | | F. Yuka Akizuki; says ボク, not a boy | Yui |
| ゆ～ゆ | Yuyu | | Lisa's name for Yuka | |
| 霧子 / キリコ | Kiriko | | F. Kiriko Kurizuka | |
| 霧さん | Kiri-san | | Lisa's name for Kiriko | |
| 久利塚 | Kurizuka | | | Kuritsuka |
| 百合香 / ユリカ | Yurika | | F. Yurika Seyama, adult doctor who looks like a child | |
| 瀬山 / 瀬川 | Seyama | | 瀬川 is a slip in the original | Segawa |
| イルミナ | Illumina | | F. Lisa's mother | Ilumina |
| 浄華 / シズカ / 静香 | Shizuka | | F. Shizuka Kamo; 静香 is her ancestor of the same name | Joka |
| しーちゃん | Shii-chan | | Lisa's name for Shizuka | |
| 賀茂 / 加茂 | Kamo | | | |
| 留美 / ルミ | Rumi | | F. Rumi Sasagawa | |
| ルーミ | Lumi | | Rumi's stage name; related but not the same | |
| るーみん | Lumin | | Lisa's name for her | |
| 笹川 | Sasagawa | | | |
| ミミ | Mimi | | F. Mimi Nekono, homeroom teacher. ミミちゃん先生 = Mimi-chan-sensei | |
| 猫乃 | Nekono | | | |
| 映美 / エイミ / 詠美 | Eimi | | F. Eimi Natori, newspaper club | Amy |
| 上っち | Kamicchi | | Eimi's name for the hero | |
| 名取 | Natori | | | |
| 美空 / ミソラ | Misora | | F. Misora Himikawa | |
| 氷見河 | Himikawa | | | |
| 奈々 / ナナ | Nana | | F. Nana Shichimei, says her own name for "I" | |
| 七名 | Shichimei | | | |
| ヌエ | Nue | | F. Nue Shido, police officer | |
| 紫藤 | Shido | | | |
| 一式 | Isshiki | | Ai Isshiki, F, nurse (speaker plate アイ = Ai) | |
| 澪 / ミオ | Mio | | F. Mio Kurune, librarian | |
| 九流根 | Kurune | | | |
| 瑞樹 / ミズキ | Mizuki | | F. Mizuki Nishino, university student | |
| 樹姉ちゃん | Ki-neechan | | Lisa's clipped name for Mizuki | |
| 西野 | Nishino | | | |
| 麻美 / 麻実 / マミ | Mami | | F. Mami Jinguji, office worker | Asami |
| 神宮寺 | Jinguji | | | |
| 利里香 / リリカ | Ririka | | F. Ririka Nogawa, laundry | Lirika, Lyrica |
| 野川 | Nogawa | | | |
| ノエル | Noel | | F. speaks of herself as Noel | |
| 蓮華 / レンカ | Renka | | F. Renka Daimeiji | |
| 大冥寺 / 宮小路 | Daimeiji | | the script says 大冥寺（だいめいじ）; 宮小路 only in an unused field | |
| 上条 | Kamijo | | the hero's surname; his given name is the code @un> (default Takumi) | Kamijou |
| ヒビキ / 響さん / 上条響 / 響ちゃん | Hibiki | | F. the hero's mother, 響 (the verb 響く is no name) | |
| 服部 / ハットリ | Hattori | | M. Shinichi Hattori | |
| 真一 | Shinichi | | | |
| 草月 / ソウゲツ | Sogetsu | | M. Sogetsu Akizuki, Yuka's grandfather, dojo master | Sougetsu |
| 秋月 | Akizuki | | also the shrine and dojo; one old card has "Akiduki" | Akiduki |
| 牙城 / ガジョウ | Gajo | | M, camp speech. Tsutomu Gajo, owner of Gamerssu | Gajou |
| 桜花 / オウカ | Oka / Cherry Blossom | | "Cherry Blossom" only for the judo trousers (protectordata_135). Presents as F. Oka Matoki, vice principal; see the late reveal in docs/synopsis.md | Ouka |
| 真時 | Matoki | | reading not given; ours | |
| 大和 / ヤマト | Yamato | | M, the principal | |
| 恭介 / キョウスケ | Kyosuke | | M. Lisa's father | |
| 八神 / ヤガミ | Yagami | | M. Take Yagami, street stall, Kansai speech | |
| 進藤 / シンドウ | Shindo | | M. Shota Shindo | |
| 犬神 / イヌガミ | Inugami | | M. Tatsuya Inugami, delinquent | |
| 下条 | Shimojo | | teacher | |
| みみこ | Mimiko | | heroine of the anime | |
| 魔法少女みみこ | Magical Girl Mimiko | | | |
| ロボ | Robo | | Mimiko's spirit, Kansai speech | |
| コロ | Koro | | the puppy | |
| くろちゃん | Kuro-chan | | Shizuka's phone strap | |
| 昌一 | Shoichi | | ancestor savior | |
| レイナリア | Reinaria | | F. Queen of Litina Guard | |
| リティナサラス＝Ｆ＝ルーン | Litina Salas F. Rune | | Lisa's true name | |
| オウマ | Oma | | M. old schemer | Ouma |
| オルティンカ=ウル＝マグナ | Ortinka Ur Magna | | Oma's true name | |
| ガラーシャ | Garasha | | M. king of Putra Guard | Galasha |
| ウィスクベリ | Wiskberi | | M. the former king | Whiskbery |
| ダークナイト | Dark Knight | | keep gender-neutral before scenario 016 | |
| 黒騎士 | black knight / Black Knight | | | |
| ファル | Fal | | M, boyish, winged | Far, Phal |
| ルネ | Renee | | F, mermaid | Rune, Lune |
| スイセン | Suisen | | feminine speech, called オカマ; avoid pronouns. The name means narcissus | |
| ゴトビキ | Gotobiki | | M, giant toad | |
| ルガル | Lugal | | M, warrior | Rugal |

## Epithets
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 疾風のファル | Fal the Gale | | | |
| 妖艶のルネ | Renee the Enchantress | | | |
| 謀略のスイセン | Suisen the Schemer | | | |
| 暴食のゴトビキ | Gotobiki the Glutton | | | |
| 修羅のルガル | Lugal the Asura | | | |
| 暴君ガラーシャ | Garasha the Tyrant | | | |
| 混沌のオウマ | Oma of Chaos | | | |
| 五将軍 | Five Generals | | | |
| 暴君 | Tyrant | | title, and the name of Garasha's Dis Crystal | |
| 覇王 | Overlord | | title, and the name of Wiskberi's Dis Crystal | Hao, Conqueror |

## Places
"card" = the English printed under the Japanese on the game's own location card; cards are redrawn to match this table.

| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| リティナ | Litina | | card "Litina Shell" (D9) | Ritina |
| リティナガード | Litina Guard | | the other world | |
| リティナシェル | Litina Shell | | the queen's stronghold | |
| プトラ | Putra | | card "Putra Castle", under 滅びの城 | |
| プトラガード | Putra Guard | | the monsters' world | |
| サラスガード | Salas Guard | | our world | Saras |
| 平坂 | Hirasaka | | | |
| 平坂学園 | Hirasaka Academy / Academy Rooftop | | | |
| 平坂商店街 | Hirasaka Shopping Street | | | |
| 平坂児童公園 | Hirasaka Children's Park | | | |
| 平坂図書館 | Hirasaka Library | | | |
| 平坂総合病院 | Hirasaka General Hospital | | | |
| 秋月神社 | Akizuki Shrine | | | |
| 秋月道場 | Akizuki Dojo | | | |
| 秋月流 | Akizuki style / Akizuki-style | | | |
| 瀬山クリニック | Seyama Clinic | | | |
| 秋ヶ原 | Akigahara | | plays on Akihabara | |
| 秋ヶ原電気街 | Akigahara Electric Town | | | |
| 野川クリーニング | Nogawa Laundry | | card | |
| 河川敷 | Riverbank / riverbank | | card "Riverbed"; the same on the town map, place plate and card | Riverside |
| 住宅街 | Residential Area / residential area | | card "Street"; the same on the town map, place plate and card | Residential Street |
| ゲーマーっす | Gamerssu | | Gajo's shop; plays on the chain Gamers | |
| ドンキホーテ | Don Quixote | | the cafe where Yu works | |
| 第一研究所 | First Laboratory | | | |
| 悠久の平原 | Eternal Plain | | card | |
| 練武の丘 | Training Hill | | card "Drill Martial Art Hill" | |
| 風宿り海岸 / 風宿りの海岸 | Windrest Shore / Windrest Beach | | card "Wind Dwelling Shore" | |
| 双璧の丘 | Twin Cliff Hill | | card "Twin Precipice Hill" | |
| 土枯の川 | Parched River | | card "Parched Soil River" | |
| 強風の谷 | Gale Canyon | | card | |
| 夢想の川 | Dream River | | card | |
| 静寂の湿地 | Silent Marsh | | card "Silence Swamp" | |
| 強者の森林 | Warrior Wood | | card "Survival Forest"; must fit the 96 px map list | |
| 繁栄の街 | Prosperity Town / Prosperity Plaza | | card | |
| 賢者の砂丘 / 賢者の砂漠 | Sage's Dunes | | | |
| 滅びの城 | Castle of Ruin / Ruin Castle | | the subtitle "Putra Castle" goes | |
| 帰天回廊 | Ascension Corridor | | card "Death Corridor" | |
| 暴虐の間 | Hall of Tyranny | | card "Tyranny Room" | |
| 混沌の間 | Hall of Chaos | | card "Chaos Room" | |

## Items / skills / terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| コスプレ力 | Cosplay Power | | | |
| プラーマ / プラーナ | prama | | the taint that made the monsters; プラーナ is a slip | prana |
| マナ | mana | | | |
| ディス結晶 | Dis Crystal | | | |
| マグナ機関 | Magna Engine | | | |
| ルーン回廊 | Rune Corridor | | | |
| 救世主 | savior / Savior | | capital for the title | saviour |
| 魔物 | monster / monsters | | | |
| 魔人 | demon | | | |
| 魔王 | Demon King / Demon Kings | | | |
| 仮想空間 | virtual space / Virtual Space | | | |
| タイラント・インパクト | Tyrant Impact | | | |
| スキル | skill | | | |
| コンテスト | contest / Breeze | | list names 春風/夏風/秋風/冬風コンテスト = Spring/Summer/Autumn/Winter Breeze | |
| 巫女コンテスト | Shrine Maiden Contest / Miko Contest | | "Miko Contest" only in the 96 px contest list | |
| 巫女 | shrine maiden / miko | | "miko" only as a costume word | |
| 御神体 / ご神体 | sacred relic | | | |
| エンジェルキュア | Angel Cure | | | |
| 生徒会長 | student council president | | | |
| 生徒会 | student council | | | |
| 新聞部 | newspaper club | | | |
| 美術部 | art club | | | |
| 写真部 | photo club | | | |
| 親衛隊 | Royal Guard | | Kiriko's fans | |
| ＫＦＣ / KFC | KFC | | Kiriko-sama Fan Club, the chicken joke stays | |
| 萌えバト | Moe Battle / MoeBattle | | arcade and online game | |
| ご主人様 | Master / master | | | |
| 博士 | Doc / Doctor / Dr. / scientist | | the hero calls Yurika "Doc" | |
| 時事商品 | Seasonal Goods / seasonal goods | | shop button | |
| ツンデレ | tsundere | | | |

| 体調不良 | Sickness / Sick | | status ailments, one fixed word each | |
| 凍傷 | Frostbite | | | |
| 火傷 | Burn / burn | | | |
| 麻痺 | Paralysis / paralyze | | | |
| 睡眠 | Sleep / sleep | | also 眠り | |
| 気絶 | Stun / stun / faint / pass out / passed out / out cold / unconscious | | | |
| 混乱 | Confusion / confuse / confusion | | | |
| 魅了 | Charm / charm | | | |
| 狂乱 | Frenzy / frenzy | | | |
| 呪い | Curse / curse | | | |

## Patterns for tables and help lines
- Skill help, three lines, breaks written as `[n]` where the Japanese has them: flavour, then `消費MP18　射程：0-0　範囲：2-3` ->
  `MP 18  Range 0-0  Area 2-3` (two spaces between), then the effect.
- 小/中/大ダメージ -> light / medium / heavy damage. 対象ユニットに -> "to one unit", 周囲のユニットに -> "to all units nearby", 範囲内のユニットに -> "to all units
  in the area", 直線状/一列 -> "to all units in a line", 前方の -> "to units in front".
- STR上昇10% -> `STR +10%`. ＋　魅了 -> `+ Charm`. HP回復（小/中/大） -> restores a little / some / a lot of HP.
- Names of items, equipment and skills: title case, no article, at most the letters the limit column gives. Real-world things get their
  everyday English name (布団たたき Futon Beater), puns get a pun. The same Japanese word has the same English in every table.
- Monster species: モチ Mochi, カエル Frog, クリオネ Sea Angel, ひつじ巻き/羊巻き Sheep Roll, くわがた Stag Beetle (weapondata_095 "Stagbeetle 1 Arms": one pixel short, until phase 7's small letters), ヘビ魚/蛇魚 Snakefish, イッカク/一角獣 Narwhal,
  イエティ Yeti, ギョジン/魚人 Fishman, ふくろう Owl. A number after it stays: `Mochi 1`.
- Names of single monsters (enemydata, namelist_enemy) are jokes on food, bands and brands: use the known word when the katakana is one
  (キナコ Kinako, サーモン Salmon, ミカエル Michael), else Hepburn without macrons.

## Words the tables settled (dialogue follows them)
- Plates and types: シカイ Host, ザマス Dahling (zamasu speech = "dahling"), じい Jii, マッハ Mach, とりまき Lackey, チンピラ Thug, やじうま Onlooker, じょうれん Regular, つきびと
  Attendant, ししょう/でし Master/Disciple, てんちょう Manager. 審査委員長 Head Judge, オタク審査員 Otaku Judge, 子ども審査員 Kid Judge.
- Ailments and boosts: 暗闇 Blindness, ど忘れ/度忘れ Amnesia, 倍速 Haste, 鈍足 Slow, 興奮 Excitement, 沈静 Calm, 脱力 Lethargy, 状態異常 status ailments.
- Contests: ミス平坂２年Ｂ組 Miss Hirasaka 2-B, お姉さま争奪バトル Onee-sama Battle, グラマーVSスリム Curvy VS Slim, 萌えっ子No.1 No. 1 Moe Girl, クールグランプリ Cool
  Grand Prix, ゴージャスショー Gorgeous Show, チャームクイーン Charm Queen, ヤマトナデシコ Yamato Nadeshiko, ミス俺の嫁 Miss My Waifu, ミスビッグボイン Miss Big Boobs,
  ミス男の浪漫 Miss Man's Dream, EDF入隊試験 EDF Entry Exam, ちゃんばら講習会 Chanbara Class, アイドル入門試験 Idol Entry Exam. アピールタイム appeal time.
- Clothes and things: カチューシャ Maid Headband, ブルマ Bloomers, スクール水着 School Swimsuit, 地球防衛軍 Earth Defense Force, 負け犬 Loser, こいのぼり Carp Streamer.
- Works inside the game: 宇宙武士マサムネ Space Samurai Masamune, ベルとミイと気紛れ妖精 Bell, Mummie and the Fickle Fairy, THE 超能力少女 THE Psychic Girl,
  電波ガール Airwave Girl, ねここ軍曹 Sergeant Nekoko.
- 第N話 Episode N:, 奥地 Inner / Deep, 通信対戦 multiplayer, 自由行動 free time, クリアデータ Clear Data, リティナガーズ Litina Guards.

| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| オウマ様 | Oma-sama / Master Oma | | the generals to Oma | |
| ガラーシャ様 / 暴君ガラーシャ様 / ウィスクベリ様 | -sama / Lord / lord / the great | | his court: "Lord Garasha", "my lord Garasha"; of himself (ガラーシャ様だ) "the great Garasha" | |
| 博士様 | Doc-sama | | the hero's mock grovelling | |
| 由宇姉ちゃん | Yu-neechan | | | |
| 生徒会長様 | -sama / Her Highness | | the hero's irony: "Her Highness the council president" | |
| 巫女さん | shrine maiden | | | |

## Decisions from earlier batches
- School: 特訓 special training, 日直 class duty, 補習 make-up classes, 追試 make-up test, 再テスト retest, 赤点 failing grades, 学園祭 school festival, 文化祭
  culture festival, 校長 Principal, 教頭 Vice Principal, 風紀 public morals, 中央公園 Central Park, 倉庫 (dojo) storehouse.
- 師範 (Nue of Sogetsu) Master. ご主人様係/メイド係 Master duty/maid duty. 会長さん (Lisa to Kiriko) Miss President.
- 面白い as Kiriko's keyword: amusing. 魂テスト (002_05, Hattori mishears コンテスト): Combust-Test. 付き合ってほしい taken two ways: "go with me" / "go with
  you to what?". うさぎとカメ the tortoise and the hare. オカマ野郎 drag queen. 不戦敗 lose by default. 絶交 our friendship is over.
- 非物質 non-matter (汚染非物質 contaminated non-matter, 万能非物質 all-purpose non-matter), 必殺技 special move, 資料室 reference room, 紹介状 letter of
  introduction, 仲間 (recruits) teammates, 神様 (Eriko's anonymous adviser) God, 残り行動回数 actions left, 会話 (map button) Talk.
- COSPLAY spelled out (001_04): "Convert Out Soul, Provide Latent Aether Yield." / "Control Out Split, Permanent Latent Aether Yield."
- 博士: the hero "Doc", others "Doctor". 百合香先生 Yurika-sensei. お母さん (Lisa to Illumina) Mom. 先代 (Garasha) my predecessor. MMPBG, Dream Station
  Portable (DSP) as in the original.
- Oma says "you" to everyone, never "ye"; the rest of the old-villain voice as in the style reference.
- Each other's parents (おばさん/おじさん): Hibiki-san, Illumina-san, Kyosuke-san; Hibiki of herself "me", once "this old lady".
- 共存 coexistence (the Dark Knight's aim; 目的 aim). Said earlier, quoted later: "I too was somewhat out of sorts" and "we'd settle this someday" (Dark
  Knight, 159_00_035/036), "I'm stumped" (お手上げ, Yurika, 014), "next time, I'd be the one protecting you" (the forgotten promise, 009_09).
- The Dark Knight and the Knight's old friend get no he/she from the narration or the heroes before the reveal.
- 彼氏 (Inugami to the hero) lover boy. 正妻 lawful wife. 理事長 chairman of the board. 校長室 principal's office. 秋祭り autumn festival. 転校生 transfer
  student. 踏切 railroad crossing. 事情聴取 give a statement. 甲斐性なし good-for-nothing. 灯台下暗し "Darkest under the lamp, they say".
- Koro is "he": がう Arf / Rarf (angry), ぐるるる Grrrr, くぅん Whiiine, キャイン Yipe. ヒヒーン (Narwhal) Neeeigh!
- 捕獲粘液 capture slime, 北極/南極パフェ North/South Pole Parfait, 盗撮 creepshots, 愛の戦士 warrior of love (Shindo), 駆け落ち elope, 抜け道 secret passage.
- 果たし状 letter of challenge, 強襲側/防衛側 assault team/defense team, 黄泉の国の主 lord of the underworld, 切り札 trump card, 身代わり stand-in, 戸籍 family
  register, 死亡フラグ death flag.
- Side stories: 運命の人 (Nana) destined one, 奈々 as "I" → "Nana" with third-person verbs, お嬢様 (Jii to Nana) young mistress, お若い方 (Jii to the hero) young
  sir, 影薄いですし (Misora) "I don't have much presence, after all", 瑞樹姉 Mizuki-nee, 瀬山先生 Seyama-sensei (Dr. Seyama in 118_06, where Ririka asks "What kind of doctor?"), 受身 breakfalls, 交番 police box, 悪・即・斬 "Swift death to evil",
  タイムサービスの女王 Queen of the Limited-Time Sale, 突撃陣形 charge formation, 反撃陣形 counter formation, オメガ (hamburgers) Omega, 掃除用具入れ broom closet.
- 高天原 Takamagahara, 天津神 the heavenly gods, 鬼 oni, 陰陽師 onmyoji, 宝玉 jewel, 魔法陣 magic circle, 記憶を封じる seal memories, 術 (Shizuka) spell, ルーンの一族
  the Rune clan, マグナの一族 the Magna clan, マグナ家 the house of Magna, 末裔 scion, 回廊を紡ぐ技術 the art of weaving corridors, 永久機関 perpetual motion
  machine, 動力炉 power reactor, 研究所 laboratory, 黒歴史 dark history, 存在が軽い lighter existence, ０時 midnight.
- Onmyodo: 急々如律令 "Swift as the law commands", 破魔招雷 "Banish evil, call the thunder", 結界呪法ヶ参ノ型 "Barrier rite, third form", 物忌み Seclusion,
  バン、ウン、タラク、キリク、アク "Ban, Un, Taraku, Kiriku, Aku".
- Lisa's お母さん: "Mom" for Illumina, "Mother" for Reinaria. 上条様 (Reinaria) Kamijo-sama. 時間軸 time axis. 開通/開放/具現 (Rune Corridor) opening / release /
  embodiment. 寂しがり屋 get lonely easily. 副賞 extra prize. 顧問 coach. 教育的指導 "Disciplinary action". 映美ちゃん様 Lady Eimi-chan. お化け spooks, 妖怪 goblins.
- Akizuki style: 口伝 oral teaching, 奥義 secret technique, 極意 secret, 試練 trial, 手合わせ bout, 姉弟子 senior disciple. The precept, the same everywhere:
  "Doubt yourself. Trust your friends. Doubt today. Trust tomorrow. Doubt your mind. Trust your feelings."
- Eimi's nicknames: エリちん Eri-chin, リサっち Lisacchi, 結っぺ Yuppe, 霧子会長 President Kiriko, 会長 the Prez. 久利塚会長 President Kurizuka. 瑞樹お姉ちゃん
  Mizuki-neechan. 副会長 vice president. モノノケ mononoke. 脳筋 meathead. 鳥頭 birdbrain. 仮想世界 virtual world. 魔界 demon world. フィールド効果 field effect.
- クレーンゲーム claw machine, 格ゲー fighting games, 音ゲー rhythm games, 指きり pinky swear, 人工呼吸 mouth-to-mouth, お約束 running gag, 会員番号 Member No.,
  ムードクラッシャー Mood Crusher, 記憶の空白 gap in one's memory, 現代の救世主 saviors of the present age.
- よく来たわね (Yurika's recording, 018_03 and 190) "So, you made it." 女王さま Your Majesty.
- 猫目石 cat's eye stone, パワーストーン power stone, 犬/猫のキーホルダー dog/cat keychain, 時計 (the transfer device) watch, 露天 stall.
