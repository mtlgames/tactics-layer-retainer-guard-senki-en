-- view.lua: string viewer. Shows every message and choice of one scenario, one after the other, in the game's own box.
-- Load it after warp.lua (tools/debug/view.py does this and lists the ids):
--   --script tools/debug/warp.lua --var "SCENE=[[story_005_01]]" --script tools/debug/view.lua --var VIEW=1
--   VIEW_FROM=N VIEW_TO=N   only the Nth to Nth line of the scenario (0-based, messages and choices in file order)
--   VIEW_SHOTS=1            a shot of each line, <scn>_<event>_<command>.png, once it has finished typing; without it only
--                           of some lines, so view.py can see that the box is really on screen
--   VIEW_HOLD=30            frames between the last press that completes a line and its shot
-- Log: "TEXT <scn>_<event>_<command>" when the game has started drawing that line, "VIEW END <count>" after the last.
-- How: a script event holds a list of command objects and the index of the next one. When the first real message is on
-- screen, its slot is pinned: each next line's object goes into that slot and the index is set back to it.
local r8, r32, w32 = memory.readbyte, memory.readdword, memory.writedword
local G_PTR, M_PTR = 0x0207ae9c, 0x0207aea0
local w8 = memory.writebyte
local STORY, G_SCN, S_SCRIPT = 3, 0x518, 0x736f8
local BATTLE, B_SCRIPT = 5, 0x2dc
local MESSAGE, CHOICE = 0x0206de80, 0x0206d900 -- class tables of opcodes 01 and 02
local w16, TARGETS = memory.writeword, 0x144 -- in a choice object
local HOLD = VIEW_HOLD or 30

local function ptr(a) return a >= 0x02000000 and a < 0x02400000 end

local list, slot, now, t, shot
local function lines(p, scn)
  local out = {}
  for e = 0, r32(p + 8) - 1 do
    local ev = r32(p + 0xc + e * 4)
    for c = 0, r32(ev + 0x10) - 1 do
      local o = r32(r32(ev + 0x14) + c * 4)
      if ptr(o) and (r32(o) == MESSAGE or r32(o) == CHOICE) then
        out[#out + 1] = { obj = o, id = string.format("%03d_%02d_%03d", scn, e, c) }
      end
    end
  end
  L.log("VIEW script " .. scn .. " lines " .. #out)
  return out
end

-- VIEW_FILE: rows "id<TAB>hex<TAB>hex<TAB>hex", the bytes of a message's three lines: any text, in the box of the scene
-- that is running (battle scripts: only their own battle loads them, so view.py shows them this way)
local function rows(path)
  local out = {}
  for l in io.lines(path) do
    local id, a, b, c = l:match("^(%S+)\t(%x*)\t(%x*)\t(%x*)")
    if id then out[#out + 1] = { id = id, text = { a, b, c } } end
  end
  return out
end

local function put(i)
  now = i
  if list[i] then
    if list[i].text then
      for k, hex in ipairs(list[i].text) do
        local at = slot.first + 4 + (k - 1) * 64
        for j = 0, 63 do w8(at + j, tonumber(hex:sub(j * 2 + 1, j * 2 + 2), 16) or 0) end
      end
      w32(slot.at, slot.first)
    else
      local o = list[i].obj
      w32(slot.at, o)
      -- a picked answer jumps to its command number: point all five back at the slot, or the scene's own code runs
      if r32(o) == CHOICE then for j = 0, 4 do w16(o + TARGETS + j * 2, slot.k) end end
    end
    w32(slot.ev + 0x18, slot.k)
  end
end

if VIEW then
  L.on_frame(function(n)
    local g, m = r32(G_PTR), r32(M_PTR)
    if not ptr(m) or r32(m + 8) ~= 0 then return end
    local cur, p, scn = r32(m + 4)
    if cur == STORY then p, scn = r32(r32(m) + S_SCRIPT), r32(g + G_SCN)
    elseif cur == BATTLE and VIEW_FILE then p, scn = r32(r32(m) + B_SCRIPT), 0
    else return end
    if not ptr(p) then return end
    if not slot then
      local e = r32(p + 0x10c)
      if e >= 64 then return end
      local ev = r32(p + 0xc + e * 4)
      local k = r32(ev + 0x18) - 1
      if k < 0 then return end
      local at = r32(ev + 0x14) + k * 4
      if r32(r32(at)) ~= MESSAGE then return end
      list = VIEW_FILE and rows(VIEW_FILE) or lines(p, scn)
      slot = { ev = ev, k = k, at = at, first = r32(at), e = e }
      while #list > (VIEW_TO or 99999) + 1 do table.remove(list) end
      L.log("VIEW slot " .. k .. " lines " .. #list .. " frame " .. n)
      put((VIEW_FROM or 0) + 1)
      t = n
      return
    end
    if not list then return end
    if not list[now] then error("view.lua: no line " .. now .. " of " .. #list) end
    if r32(slot.ev + 0x18) ~= slot.k and not shot then -- taken: this line is being drawn
      L.log("TEXT " .. list[now].id .. " " .. n)
      shot, t = n, n
    elseif shot and n - shot == 6 then
      local o = list[now].obj
      if not (o and r32(o) == CHOICE) then L.press("a", 4) end -- the first press completes a line, but picks an answer
    elseif shot and n - shot == 10 + HOLD then
      if VIEW_SHOTS or now % 40 == 1 or not list[now + 1] then L.shot(list[now].id .. ".png") end
    elseif shot and n - shot == 12 + HOLD then
      shot, t = nil, n
      if not list[now + 1] then
        L.log("VIEW END " .. now)
        list = nil
        L.stop()
        return
      end
      put(now + 1)
      L.press("a", 4)
    elseif not shot and (n - t) % 12 == 11 then
      w32(slot.ev + 0x18, slot.k)
      L.press("a", 4)
    end
  end)
end
