-- warp.lua: from a cold boot to any scene, by name. How it works: docs/re/scenes.md. The proven list: scenes.tsv.
--   emu.py ROM --out DIR --script tools/debug/warp.lua --var "SCENE=[[battle_03]]" --frames 2400 --shot-every 200 --sheet
-- Numbered scenes take any value the game has files for:
--   story_NNN         scenario NNN from its own start      story_NNN_EE[_CCC]  its event EE [from command CCC]
--   battle_SS         stage SS                             contest_CC          contest CC (1-29)
-- Menu scenes: the SCENES table below; each plays its own key presses once the game is up.
-- Options, each --var NAME=value:
--   PRESS=[[60 -;6 a]]    presses once the scene is up, in place of the scene's own
--   ALL=1                 whole party joined, three of everything, skills and items equipped, play data complete
--   SETVARS=[[118=20]]    progress variables, decimal
--   POKE=[[200fa=82a0]]   bytes at an offset into the progress object, hex; several with ";" (names, money: save.py)
--   GOD=1 WIN=1 LOSE=1    battle: own side stays full / the enemy's or own HP stays 0, from AT frames (600) into the scene
--   WEAK=1 EXP=99         battle: enemies have 1 HP and can't dodge / own side has at least N experience points. Give AT=1500
--                         with WEAK: until the units are placed the game doesn't mark which are yours
--   DUMPS=[[1200,1300]]   4 MB RAM dumps ram_<frame>.bin (flags.py)
-- Method: start a new game at the title (frame 392 on), let the game's own set-up code run, then change what the scene
-- manager was told to load. scene_states.py passes SCENE_FLAG/SCENE_VAL and reads SCENE_OK/SCENE_FAIL.
local r8, r16, r32 = memory.readbyte, memory.readword, memory.readdword
local w8, w16, w32 = memory.writebyte, memory.writeword, memory.writedword

-- G = progress and party object, M = scene manager. Offsets in docs/re/scenes.md.
local G_PTR, M_PTR = 0x0207ae9c, 0x0207aea0
local G_VAR, G_SCN, G_STAGE, G_CONTEST = 0x418, 0x518, 0x51c, 0x51e
local M_CUR, M_NEXT = 4, 8
local TITLE, STORY, PARTY, BATTLE, CONTEST, ROLL = 2, 3, 4, 5, 6, 9
local S_MODE, S_SCRIPT, S_WINDOW = 0x53aa4, 0x736f8, 0x47a7c -- in the STORY scene object
local function ptr(a) return a >= 0x02000000 and a < 0x02400000 end

-- Key sequences shared by scenes
local MENU = "900 -;6 start;300 -;" -- the title's main menu
local DATA = MENU .. "6 down;40 -;6 down;40 -;6 down;40 -;6 a;100 -;" -- its play data page
local X = "200 -;6 x;60 -;" -- the X menu
local function right(n) return "200 -;" .. ("6 r;30 -;"):rep(n) .. "30 -;6 a;60 -;" end -- town: nth place, enter it
local CLEANER, GAMER = right(5), right(6)
local SHOP = "6 down;30 -;6 a;300 -;"
local BUY, SELL = SHOP .. "6 left;40 -;6 a;200 -;6 a;100 -;", SHOP .. "6 t165,92;200 -;6 a;100 -;"
local READY = "700 -;6 a;60 -;6 a;60 -;6 a;60 -;6 t229,141;200 -;" -- battle: place two units, press start
local FIGHT = READY .. "6 left;40 -;6 a;750 -;" -- the first unit's command icons
local NEAR = FIGHT .. "6 left;40 -;6 a;100 -;6 a;900 -;6 right;40 -;6 a;150 -;6 right;40 -;6 a;" -- wait a turn, attack who came
local STOCK ="118=21,0=1,190=1,191=1" -- progress far enough for every shelf

-- where: the state it starts in. keys: presses. frames: run length (scenes.tsv repeats it).
local title = { title = true }
local town = { scn = 67, all = true, vars = STOCK }
local party = { scn = 40, mode = 1, all = true }
local fight = { next = BATTLE, stage = 0, all = true }
local show = { next = CONTEST, contest = 5, all = true }
local SCENES = {
  title_logo = { title, frames = 1000 },
  title_menu = { title, keys = MENU, frames = 1700 },
  title_load_empty = { title, keys = MENU .. "6 down;40 -;6 a;200 -", frames = 1900 },
  title_options = { title, keys = MENU .. "6 up;40 -;6 a;200 -", frames = 1900 },
  name_ask = { title, keys = MENU .. "6 a;400 -", frames = 2100 },
  name_kana = { title, keys = MENU .. "6 a;400 -;6 a;100 -", frames = 2200 },
  name_letters = { title, keys = MENU .. "6 a;400 -;6 a;100 -;6 t204,101;100 -", frames = 2300 },
  name_confirm = { title, keys = MENU .. "6 a;400 -;6 a;100 -;6 t204,128;100 -", frames = 2300 },
  prologue = { title, keys = MENU .. "6 a;400 -;6 a;100 -;6 t204,128;160 -;6 left;40 -;6 a;200 -", frames = 3000 },
  skip_chapter = { { scn = 0, vars = "0=102" }, frames = 800 },
  data_menu = { title, keys = DATA, all = true, frames = 1900 },
  data_units = { title, keys = DATA .. "6 a;250 -", all = true, frames = 2100 },
  data_costumes = { title, keys = DATA .. "6 down;60 -;6 a;250 -", all = true, frames = 2200 },
  data_events = { title, keys = DATA .. "6 down;60 -;6 down;60 -;6 a;250 -", all = true, frames = 2300 },
  data_battles = { title, keys = DATA .. "6 down;60 -;6 down;60 -;6 down;60 -;6 a;250 -", all = true, frames = 2350 },

  town_map = { town, frames = 900 },
  town_menu = { town, keys = X, frames = 1000 },
  town_save = { town, keys = X .. "6 a;200 -", frames = 1100 },
  town_load = { town, keys = X .. "6 down;40 -;6 a;200 -", frames = 1100 },
  town_options = { town, keys = X .. "6 up;40 -;6 a;200 -", frames = 1100 },
  town_talk = { town, keys = right(1), frames = 1000 },
  town_shops = { town, keys = GAMER, frames = 1100 },
  cleaner = { town, keys = CLEANER .. SHOP, frames = 1400 },
  cleaner_buy = { town, keys = CLEANER .. BUY, frames = 1700 },
  cleaner_sell = { town, keys = CLEANER .. SELL, frames = 1700 },
  gamer = { town, keys = GAMER .. SHOP, frames = 1500 },
  gamer_buy = { town, keys = GAMER .. BUY, frames = 1800 },
  gamer_buy_help = { town, keys = GAMER .. BUY .. "6 y;100 -", frames = 1900 },
  gamer_buy_stats = { town, keys = GAMER .. BUY .. "6 x;100 -", frames = 1900 },
  gamer_sell = { town, keys = GAMER .. SELL, frames = 1800 },
  gamer_special = { town, keys = GAMER .. "6 down;30 -;6 down;30 -;6 a;200 -", frames = 1400 },
  gamer_wifi = { town, keys = GAMER .. "6 up;30 -;6 a;200 -", frames = 1400 },

  party = { party, frames = 900 },
  party_menu = { party, keys = X, frames = 1000 },
  party_dress = { party, keys = "300 -;6 a;150 -", frames = 1100 },
  party_dress_help = { party, keys = "300 -;6 a;150 -;6 a;100 -;6 down;60 -;6 y;100 -", frames = 1300 },
  party_dress_stats = { party, keys = "300 -;6 a;150 -;6 a;100 -;6 down;60 -;6 x;100 -", frames = 1300 },
  party_weapon = { party, keys = "300 -;6 a;150 -;6 down;40 -;6 down;40 -;6 down;40 -;6 down;40 -;6 down;40 -;6 a;60 -;6 y;100 -", frames = 1500 },
  party_skill = { party, keys = "300 -;6 a;150 -;6 up;40 -;6 up;40 -;6 a;60 -;6 a;100 -;6 y;100 -", frames = 1500 },
  party_cloth = { party, keys = "300 -;6 a;150 -;6 up;40 -;6 up;40 -;6 up;40 -;6 a;60 -;6 y;100 -", frames = 1500 },
  bag = { party, keys = X .. "6 down;30 -;6 a;200 -", frames = 1100 },
  bag_weapon = { party, keys = X .. "6 down;30 -;6 a;200 -;6 up;40 -;6 up;40 -;6 up;40 -;6 a;60 -;6 y;100 -", frames = 1500 },
  bag_item = { party, keys = X .. "6 down;30 -;6 a;200 -;6 up;40 -;6 up;40 -;6 a;60 -;6 y;100 -", frames = 1450 },
  bag_cloth = { party, keys = X .. "6 down;30 -;6 a;200 -;6 up;40 -;6 a;60 -;6 y;100 -", frames = 1400 },
  party_sort = { party, keys = X .. "6 down;30 -;6 down;30 -;6 a;150 -", frames = 1100 },
  party_team_name = { party, keys = X .. "6 up;30 -;6 up;30 -;6 a;200 -", frames = 1150 },
  party_dismiss = { party, keys = X .. "6 up;30 -;6 a;150 -", frames = 1050 },

  fight_deploy = { fight, keys = "700 -;6 a;60 -;6 a;60 -;6 a;60 -", frames = 1500 },
  fight_ready = { fight, keys = READY, frames = 1650 },
  fight_commands = { fight, keys = FIGHT, frames = 2450 },
  fight_move = { fight, keys = FIGHT .. "6 a;150 -", frames = 2600 },
  fight_attack = { fight, keys = FIGHT .. "6 right;40 -;6 a;150 -", frames = 2650 },
  fight_skills = { fight, keys = FIGHT .. "6 right;40 -;6 right;40 -;6 a;150 -", frames = 2700 },
  fight_skill_help = { fight, keys = FIGHT .. "6 right;40 -;6 right;40 -;6 a;150 -;6 y;100 -", frames = 2800 },
  fight_items = { fight, keys = FIGHT .. "6 left;40 -;6 left;40 -;6 a;150 -", frames = 2700 },
  fight_look = { fight, keys = FIGHT .. "6 b;100 -", frames = 2600 },
  fight_menu = { fight, keys = FIGHT .. "6 x;100 -", frames = 2600 },
  fight_goals = { fight, keys = FIGHT .. "6 x;80 -;6 a;150 -", frames = 2700 },
  fight_quit = { fight, keys = FIGHT .. "6 x;80 -;6 down;40 -;6 a;150 -", frames = 2750 },
  fight_suspend = { fight, keys = FIGHT .. "6 x;80 -;6 down;40 -;6 down;40 -;6 a;150 -", frames = 2800 },
  fight_options = { fight, keys = FIGHT .. "6 x;80 -;6 up;40 -;6 a;150 -", frames = 2750 },
  fight_won = { fight, keys = FIGHT .. "6 left;40 -;6 a;100 -;6 a;400 -", win = 1900, frames = 3100 },
  fight_lost = { fight, keys = FIGHT .. "6 left;40 -;6 a;100 -;6 a;400 -", lose = 1900, frames = 3100 },

  fight_preview = { fight, keys = NEAR .. "100 -", weak = true, god = true, at = 1500, frames = 3800 },
  fight_level_up = { fight, keys = NEAR .. "100 -;6 a;300 -", weak = true, god = true, exp = 99, at = 1500, frames = 4060 },
  fight_after = { fight, keys = FIGHT .. "6 left;40 -;6 a;100 -;6 a;700 -;6 a;400 -", win = 1900, frames = 4000 },
  fight_game_over = { fight, keys = FIGHT .. "6 left;40 -;6 a;100 -;6 a;700 -;6 t157,129;60 -;6 a;150 -", lose = 1900, frames = 3600 },
  fight_resume = { fight, keys = FIGHT .. "6 x;80 -;6 down;40 -;6 down;40 -;6 a;150 -;6 left;40 -;6 a;1500 -;6 start;300 -;6 down;40 -;6 down;40 -;6 a;300 -", frames = 5000 },

  contest_pick = { show, frames = 1000 },
  contest_open = { show, keys = "300 -;6 a;60 -;6 a;300 -", frames = 1200 },
  contest_judges = { show, keys = "300 -;6 a;60 -;6 a;100 -;6 a;300 -", mash = 1900, frames = 2100 },
  contest_scores = { show, keys = "300 -;6 a;60 -;6 a;100 -;6 a;300 -", mash = 6000, frames = 6350 },
  staff_roll = { { next = ROLL }, frames = 1500 },
}

local function spec(name)
  local a, b, c = name:match("^story_(%d+)_(%d+)_(%d+)$")
  if not a then a, b = name:match("^story_(%d+)_(%d+)$") end
  if not a then a = name:match("^story_(%d+)$") end
  -- vars: in a new game the set-up event (0) of scenarios 52-66 and 72 jumps on to another scenario while it loads
  if a then return { scn = tonumber(a), ev = tonumber(b), cmd = tonumber(c), vars = b and "1=1,157=1,116=2" } end
  a = name:match("^battle_(%d+)$")
  if a then return { next = BATTLE, stage = tonumber(a) } end
  a = name:match("^contest_(%d+)$")
  if a then return { next = CONTEST, contest = tonumber(a) } end
  if name == "raw" then -- recon: any start state, from the R_ variables
    return { next = R_NEXT, scn = R_SCN, ev = R_EV, cmd = R_CMD, stage = R_STAGE, contest = R_CONTEST, mode = R_MODE, title = R_TITLE }
  end
  local s = SCENES[name]
  if s then
    local out = {}
    for k, v in pairs(s[1]) do out[k] = v end
    for k, v in pairs(s) do if k ~= 1 then out[k] = v end end
    return out
  end
end

-- STATES=[[label=scene[+NAME:value,..] ...]], STATES_DIR=[[DIR/]]: no scene to look at, but a state of each one, DIR/<label>.dst,
-- taken when it is up and before any key. From there the emulator plays without a script, many times faster (tools/tour.py).
-- NAME:value sets an option for one scene (SETVARS, POKE, ALL; LATE is a POKE once the scene is up, only here). Cheats need the script and don't last.
local sc, batch, titled
local function nextState()
  local item, rest = STATES:match("^(%S+)%s*(.*)$")
  if not item then batch = nil; return false end
  STATES = rest
  local label, scene, opts = item:match("^([^=]+)=([%w_]+)%+?(.*)$")
  batch, SCENE, SETVARS, POKE, LATE, ALL = label, scene, nil, nil, nil, nil
  for k, v in opts:gmatch("(%u+):([^,]+)") do _G[k] = v:gsub("|", ",") end
  return true
end
if STATES then nextState() end
if SCENE and SCENE ~= "" then sc = spec(SCENE) or error("warp.lua: no scene " .. SCENE) end

-- Party and bag. G_BAG: owned and equipped bytes for each weapon, armour, item, skill and cloth, in that order.
-- G_SEEN: the play data's 46 units, 71 costumes, 51 events. C_GEAR: a unit's 14 equipment numbers, 6-9 skills, 10-13 items.
local G_BAG, BAG_N, G_JOINED, G_SEEN, G_END = 0x20128, 0x299, 0x2277c, 0x24c94, 0x24d3c
local G_UNIT, UNIT, UNITS, C_GEAR = 0x20658, 0x194, 21, 0x15a
local function all(g)
  for i = 0, BAG_N - 1 do if r8(g + G_BAG + i * 2) < 3 then w8(g + G_BAG + i * 2, 3) end end
  for i = 0, UNITS - 1 do
    w8(g + G_JOINED + i, 1)
    for k = 1, 4 do
      w16(g + G_UNIT + i * UNIT + C_GEAR + (5 + k) * 2, k)
      w16(g + G_UNIT + i * UNIT + C_GEAR + (9 + k) * 2, k)
    end
  end
  for a = G_SEEN, G_END - 1 do w8(g + a, 1) end
end

-- Battle cheats. U_TAB in the BATTLE scene object: 0x280 bytes per unit, first a pointer to a unit record like G_UNIT's.
local U_TAB, U_SIZE, U_MAX, U_MINE = 0x9878, 0x280, 32, 0x40
local C_EXP, HP, HPMAX, MP, MPMAX = 0xb6, 0xd4, 0xf4, 0xd6, 0xf6
local DODGE = { 0xe4, 0xe6, 0x100, 0x102 } -- DEX and AGI, and the hit and dodge values made from them
local function battle(m, age)
  local win = age > (AT or sc and sc.win or 600) and (WIN or sc and sc.win)
  local lose = age > (AT or sc and sc.lose or 600) and (LOSE or sc and sc.lose)
  local weak, exp = WEAK or sc and sc.weak, EXP or sc and sc.exp
  local god = GOD or sc and sc.god
  if age < (AT or sc and sc.at or 600) or not (win or lose or god or weak or exp) then return end
  local o = r32(m)
  for k = 0, U_MAX - 1 do
    local r = o + U_TAB + k * U_SIZE
    local u = r32(r)
    if ptr(u) then
      local mine = r32(r + U_MINE) == 1
      if (win and not mine) or (lose and mine) then w16(u + HP, 0) end
      if god and mine then w16(u + HP, r16(u + HPMAX)); w16(u + MP, r16(u + MPMAX)) end
      if weak and not mine then
        if r16(u + HP) > 1 then w16(u + HP, 1) end
        for _, at in ipairs(DODGE) do w16(u + at, 0) end
      end
      if exp and mine and r16(u + C_EXP) < exp then w16(u + C_EXP, exp) end
    end
  end
end

local function pokes(g, list)
  for at, hex in (list or ""):gmatch("(%x+)=(%x+)") do
    for j = 0, #hex / 2 - 1 do w8(g + tonumber(at, 16) + j, tonumber(hex:sub(j * 2 + 1, j * 2 + 2), 16)) end
  end
end

local function apply(g, m)
  if ALL or sc.all then all(g) end
  for i, v in (SETVARS or sc.vars or ""):gmatch("(%d+)=(%d+)") do w8(g + G_VAR + i, tonumber(v)) end
  pokes(g, POKE)
  if sc.scn then w32(g + G_SCN, sc.scn) end
  if sc.stage then w8(g + G_STAGE, sc.stage) end
  if sc.contest then w16(g + G_CONTEST, sc.contest) end
  if sc.next then w32(m + M_NEXT, sc.next) end
end

-- A flag address: 0x02xxxxxx as is; 0x1xxxxxxx offset into G, 0x2xxxxxxx into the scene object, 0x3xxxxxxx into the story
-- scene's open window, 0x4xxxxxxx into M, 0x5xxxxxxx back from G. These hold when a rebuild moves the heap.
local function where(a, g, m)
  local kind, off = math.floor(a / 0x10000000), a % 0x10000000
  if kind == 1 then return g + off end
  if kind == 4 then return m + off end
  if kind == 5 then return g - off end
  if kind == 0 then return a end
  local o = r32(m)
  if kind == 3 and ptr(o) then o = r32(o + S_WINDOW) end
  return ptr(o) and o + off or nil
end

local function press(keys)
  if batch then return end
  for step in keys:gmatch("[^;]+") do
    local n, k = step:match("^%s*(%d+)%s+(%S+)%s*$")
    if n then L.press(k, tonumber(n)) elseif step:match("%S") then error("warp.lua: bad key step '" .. step .. "'") end
  end
end

local function event(o) -- the running event of the story scene's script, -1 when none
  local p = r32(o + S_SCRIPT)
  return ptr(p) and r32(p + 0x10c) < 64 and r32(p + 0x10c) or -1
end

local lastState
local function trace(n, g, m)
  local cur, o = r32(m + M_CUR), r32(m)
  local s = string.format("scene=%d next=%d scn=%d stage=%d", cur, r32(m + M_NEXT), r32(g + G_SCN), r8(g + G_STAGE))
  if cur == STORY and ptr(o) then s = s .. " mode=" .. r32(o + S_MODE) .. " ev=" .. event(o) end
  if s ~= lastState then L.log(n .. " " .. s); lastState = s end
end

local dumps = {}
for f in (DUMPS or ""):gmatch("%d+") do dumps[tonumber(f)] = true end

local PROOFS = SCENE_FLAG and SCENE and dofile(ROOT .. "tools/debug/proofs.lua") or {} -- more words per menu scene
local phase, t0, late, lastOk = "boot", 0, 0
L.on_frame(function(n)
  local g, m = r32(G_PTR), r32(M_PTR)
  if not ptr(g) or not ptr(m) then return end
  local cur, nxt = r32(m + M_CUR), r32(m + M_NEXT)
  if batch and phase == "scene" then -- up since the last frame
    pokes(g, LATE)
    L.save_state(STATES_DIR .. batch .. ".dst")
    L.log("STATE " .. batch .. " " .. (n - late) .. " " .. (sc.keys or "")) -- the frame it would be from a cold boot
    if nextState() then
      sc = spec(SCENE) or error("warp.lua: no scene " .. SCENE)
      phase, t0, late = "boot", n, n - titled
      L.load_state(STATES_DIR .. "title.dst")
    else
      L.stop()
      phase = "end"
    end
    return
  end
  if batch and phase == "boot" and cur == TITLE and nxt == 0 and not titled then
    titled = n
    L.save_state(STATES_DIR .. "title.dst")
  end
  if sc and phase == "boot" and cur == TITLE and nxt == 0 then
    phase, t0 = "title", n
    if sc.title then
      phase = "scene"
      apply(g, m)
      press(PRESS or sc.keys or "")
    end
  elseif phase == "title" then
    if nxt == STORY then
      apply(g, m)
      phase, t0 = "load", n
      L.log("WARP " .. SCENE .. " frame " .. n)
    elseif (n - t0) % 40 == 39 then L.press((n - t0) % 80 == 39 and "start" or "a", 5) end
  elseif phase == "load" and nxt == 0 and cur == (sc.next or STORY) then
    if cur == STORY then
      local o = r32(m)
      local p = r32(o + S_SCRIPT)
      if ptr(p) and sc.ev then
        w32(p + 0x10c, sc.ev)
        w32(r32(p + 0xc + sc.ev * 4) + 0x18, sc.cmd or 0)
        w32(o + S_MODE, 10)
      end
      if sc.mode then w32(o + S_MODE, sc.mode) end
    end
    phase, t0 = "scene", n
    press(PRESS or sc.keys or "")
  elseif phase == "scene" and sc.mash and n - t0 > 900 and n < sc.mash and n % 12 == 0 then
    L.press("a", 6)
  end
  if cur == BATTLE and nxt == 0 and (phase == "scene" or not sc) then battle(m, n - t0) end
  trace(n, g, m)
  if dumps[n] then L.dump_ram("ram_" .. n .. ".bin") end
  if SCENE_FLAG then
    local at = where(SCENE_FLAG, g, m)
    local ok = (not sc or phase == "scene") and nxt == 0 and at ~= nil and r8(at) == SCENE_VAL
    if ok and sc and sc.ev then ok = cur == STORY and event(r32(m)) == sc.ev end
    if ok and PROOFS[SCENE] then
      for _, c in ipairs(PROOFS[SCENE]) do
        local a = where(c[1], g, m)
        ok = ok and a ~= nil and r32(a) == c[2]
      end
    end
    if ok ~= lastOk then L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or "-") .. " frame " .. n); lastOk = ok end
  end
end)
