# Synopsis

For translators and story reviewers. From a full read of the script (no guide or wiki covers the story). Each chapter ends with a
`scripts:` line: the files that belong to it, in story order (`tools/batches.py chapters` reads them).

**Setting.** Three worlds: Litina Guard (peaceful, ruled by Queen Reinaria), Putra Guard (monsters) and Salas Guard (ours). Girls
from our world fight with **Cosplay Power**: the hero draws power out of clothes and objects, the girls wear them. Only women can
use it. The story is a school romcom with a real war behind it; jokes and grief sit side by side, and both must land.

**Late reveals. Never give them away early, and never write a line that makes them impossible:**
- **Oka is Oma.** The vice principal Oka Matoki (polite, precise) has been the enemy schemer Oma from the start (016_05). Her early
  lines are honest-sounding; keep small oddities as they are.
- **The Dark Knight is Wiskberi**, former king of Putra Guard and its "Overlord" (016_05), once sealed into armour by Oma. Keep the
  Dark Knight free of he/she before 016. In 016_06 the wounded "Dark Knight" speaks in a girl's voice: it is **Shizuka** in the
  armour.
- **Lisa** was born in Litina (001_07), and is the queen's clone and heir (018_05); her true name is Litina Salas F. Rune. "Mother"
  means Reinaria in 017_02 and Illumina in 018_01.
- **The war's origin** (017_01): Litina's Magna Engine makes energy from mana and leaves prama as waste. They dumped it into another
  world, and that made Putra Guard and its monsters. The queen used the heroes.
- **Rumi** the idol (stage name Lumi, star of the live-action Mimiko) is the rude disguised girl of side story 021. Her lines as ???
  must not give her away before 021_06.
- **Yuka's past** (008_04): her father abused her and her mother and tried to kill them; only Yuka lived.
- **Shizuka** sealed everyone's memories after 017 (018_06).

**Branches are stored one after the other without a mark.** Near-identical lines in a row are variants (one per girl, yes/no,
win/lose), not repetition. Some entries even join the end of one path to the start of another. Translate each line on its own; do not
bridge them.

## 01 Another World, Litina Guard
Lisa asks the hero to "go with her" on the roof: not a love confession, but a trip to another world. Yu follows. Dr. Yurika explains
the three worlds. Yu, who learns that Lisa has fought alone for a month, forbids it, then goes to fight by herself; the three make up.
Battle: the first fight, then saving Yu.
scripts: scenario/scenario000.json scenario/scenario001.json scenario/scenario068.json scenario/scenario072.json scenario/scenario12[0-3].json

## 02 The Battle for Onee-sama
The hero must find members. Eriko, a first-year who worships Yu, returns from hospital and challenges Lisa to a contest; Kiriko, the
student council president, is the anonymous "God" who guides her. Training space in the Akizuki Dojo; Nue, Mizuki, Ririka. After the
win Eriko follows them to Litina and joins.
scripts: scenario/scenario002.json scenario/scenario069.json scenario/scenario07[4-6].json scenario/scenario12[45].json

## 03 Maid vs. Childhood Friend
Kiriko demands to join, invents a "maid duty" and moves into the hero's house to provoke Yu. Her boredom: talent that crushed people
who worked hard. Kiriko-Yu contest, then a kill contest the hero calls a draw.
scripts: scenario/scenario003.json scenario/scenario07[89].json scenario/scenario12[67].json

## 04 Special Training! The Shrine Maiden Contest
Painfully shy Yuka must win a shrine-maiden contest to save her shrine. Win and loss both have an aftermath. Her grandfather Sogetsu
had lied about the shrine to make her try. She protects the hurt hero in battle and joins, and starts to call him by his given name.
scripts: scenario/scenario004.json scenario/scenario08[0-3].json scenario/scenario12[89].json

## 05 A New Enemy, the Demon King
Garasha, king of Putra Guard, and his Five Generals (Fal, Renee, Suisen, Gotobiki, Lugal), with the schemer Oma. Hattori drags the hero
to Gajo's shop. Garasha's ambush overwhelms the team; Oka intervenes. Oma privately means to destroy Litina and be rid of a "burden".
scripts: scenario/scenario005.json scenario/scenario070.json scenario/scenario08[5].json scenario/scenario13[0-3].json

## 06 The Tortoise and the Hare
Kiriko quits after criticism and challenges the hero to a marathon. She had been bullied; Yu became her friend. Fal attacks on race
day; Kiriko beats him, then naps in the race so the hero can catch up, as the hare in the fable.
scripts: scenario/scenario006.json scenario/scenario08[89].json scenario/scenario13[4-7].json

## 07 Drive Them Back! The Retest
Eriko skipped make-up classes, so Yu bars her from the other world. The hero tutors her, dodging Eimi's camera and the librarian Mio.
Yu once saved timid Eriko at a culture festival. She breaks Renee's charm by insulting her, and passes.
scripts: scenario/scenario007.json scenario/scenario090.json scenario/scenario13[89].json scenario/scenario14[01].json

## 08 The Present
Yuka wants to buy Lisa a present by herself. She trains as a waitress at Yu's cafe (Don Quixote). Her past comes out. The hero gives
her a cat keychain whose meow exposes invisible Suisen; Yuka gives Lisa a dog keychain.
scripts: scenario/scenario008.json scenario/scenario09[4-8].json scenario/scenario14[2-5].json

## 09 The Creeping Threat
A cafe regular has confessed to Yu. The hero plays her boyfriend against Shindo, while an otaku stalker harasses him. As children the
three "eloped" when Yu's parents divorced; he has forgotten his promise. Gotobiki kidnaps Yu; the promise surfaces.
scripts: scenario/scenario009.json scenario/scenario103.json scenario/scenario099.json scenario/scenario100.json scenario/scenario14[6-9].json

## 10 A Friend from Another World
Lisa hides a hurt puppy, Koro, from Litina, who must go home. A cat she once saved had died. Koro's mother is the "monster". Something
is wrong between Lisa and her mother Illumina, who is badly hurt by Lugal while shielding her.
scripts: scenario/scenario010.json scenario/scenario10[6-8].json scenario/scenario15[0-3].json

## 11 The Transfer Student Is a Childhood Friend?
Shizuka Kamo, the hero's first love, returns after seven years. The delinquent Inugami has her phone; what matters is the strap
(Kuro-chan). A dating rumour upsets the team, and the Dark Knight beats them.
scripts: scenario/scenario011.json scenario/scenario109.json scenario/scenario11[01].json scenario/scenario15[45].json

## 12 A Broken Bond
The hero blames himself and the team quarrels. Shizuka takes him on a date, turns him down and shows him that his heart is with someone
else (never named: it depends on the player). The team rallies and beats the Dark Knight, whom Kiriko lets go.
scripts: scenario/scenario012.json scenario/scenario112.json scenario/scenario15[6-9].json

## 13 A Day Off
A free day: one of five dates (Lisa park, Yu cafe, Eriko shopping, Yuka shrine, Kiriko council). Then Oma opens a corridor into the
school; Hattori loses an arm and is healed in Litina. The Dark Knight steps in.
scripts: scenario/scenario013.json

## 14 The Black Knight's Challenge
Hattori is told it was a dream. The shrine's stolen relic was the "Overlord" crystal. The Dark Knight duels the team, then joins, for
coexistence between the worlds.
scripts: scenario/scenario014.json scenario/scenario11[3-5].json scenario/scenario16[0-3].json

## 15 Into Putra Guard!
Oka proposes a strike team and a defence team; the hero insists on going along. The castle is empty: Earth was the target.
scripts: scenario/scenario015.json scenario/scenario11[67].json scenario/scenario16[4-7].json

## 16 Showdown! Garasha the Tyrant
Garasha attacks; Oma holds two defenders hostage. Oka is Oma; the Dark Knight is Wiskberi. Oma takes both crystals and revives the
generals. The hurt "Dark Knight" turns out to be Shizuka, heir of the savior clan, who falls shielding the hero.
scripts: scenario/scenario016.json scenario/scenario16[89].json scenario/scenario17[01].json

## 17 The Truth of the Three Worlds
Yurika tells the war's origin and is arrested; the queen blackmails the team. Oma, as Oka, traps them at the last Magna Engine and
takes the queen and the engine.
scripts: scenario/scenario017.json scenario/scenario17[2-5].json

## 18 Feelings I Won't Give Up
The hero nearly dies of prama; the Dark Knight's strap saves him. He dreams the Knight's past. Everyone has forgotten Lisa and the other
world, but each secretly remembers. Lisa says goodbye as the queen's heir. The team decides to go after her at midnight.
scripts: scenario/scenario018.json scenario/scenario11[89].json scenario/scenario17[67].json

## 19 The Final Battle
The assault on Oma's castle. Oma is a Magna heir who made himself a monster to escape the Rune bloodline's command. Garasha and the queen
turn on him. One exchange per ally in the last fight (182).
scripts: scenario/scenario019.json scenario/scenario17[89].json scenario/scenario18[0-3].json

## 20 Endings
Garasha stays king with the Dark Knight at his side. Lisa stays as the next queen and the way closes. One ending per girl: Lisa (_02), Yu
(_03), Eriko (_04), Yuka (_05), Kiriko (_06, _07).
scripts: scenario/scenario020.json

## 21 Side stories A
Recruiting Rumi (021), Eimi (022, battle 186-187), Nana (023), Nue (024, battle 188-189), Yurika (025, battle 190-191), Ririka (026).
The practice battles 184-191 are in the dojo's virtual space.
scripts: scenario/scenario02[1-6].json scenario/scenario18[4-9].json scenario/scenario19[01].json

## 22 Side stories B
Ai (027), Illumina (028), Mimi (029), Misora (030), Mio (031), Mizuki (032), Mami (033), Hattori's Mimiko obsession (034), Noel (036),
Renka (037).
scripts: scenario/scenario02[7-9].json scenario/scenario03[0-7].json

## 23 Town
Small talk of the town's people, many with a hint for the player or a parody: school 052, shrine 053, children 054, hospital 055,
shopping street 056, laundry 057, electric town 058, Gajo's shop 059, contest hall 060, park 061, cafe 062, houses 063 and 064, dojo and
library 065.
scripts: scenario/scenario05[2-9].json scenario/scenario06[0-5].json

## 24 Items, skills, equipment and costumes
Not a story: names and help lines.
scripts: data/weapondata.json data/protectordata.json data/itemdata.json data/skilldata.json data/clothdata.json

## 25 Contests, places, people and system messages
Not a story: names, help lines, contest hosts and judges, staff roll, system messages, prologue.
scripts: *.json data/[A-Z]*.json data/[c]ontest*.json data/enemy*.json data/f*.json data/j*.json data/pos*.json data/q*.json data/sta*.json msg/*.json
