-- cycle.lua: shows many table entries one after the other on a screen that has room for one. Load it after warp.lua.
--   CYCLE_FILE=[[path]]  rows "id<TAB>PLACE=hex;PLACE=hex": the bytes each entry puts into the running game. PLACE:
--                          g+OFFSET  the progress object, master tables included (docs/re/scenes.md), hex
--                          c+OFFSET=TTTTTTTTNN  copies NN bytes of the progress object from OFFSET to TTTTTTTT, hex
--                          s+OFFSET  the running scene's object
--                          n+0       the name of every character of the party, wherever the game keeps a copy
--                          u+OFFSET  the record of every unit in a battle; e+OFFSET only the enemies'
--                        id may be several, a+b: one screen that shows both.
--   CYCLE_FROM=N       frame of the first entry; the screen must be up by then
--   CYCLE_KEYS=[[6 r]]   keys that make the game draw it again, pressed once the bytes are in
--   CYCLE_GAP=N          frames per entry (default 30), the shot <id>.png is on the last of them
-- Log: "TEXT <id> <frame>" per shot, "CYCLE END <count>" after the last, then the run ends.
if CYCLE_FILE then
  local r32, w8 = memory.readdword, memory.writebyte
  local G_PTR, M_PTR = 0x0207ae9c, 0x0207aea0
  local U_TAB, U_SIZE, U_MAX, U_MINE = 0x9878, 0x280, 32, 0x40
  local GAP = CYCLE_GAP or 30
  local rows = {}
  for l in io.lines(CYCLE_FILE) do
    local id, pokes = l:match("^(%S+)\t(%S+)")
    if id then rows[#rows + 1] = { id = id, pokes = pokes } end
  end
  local function write(at, hex)
    for j = 0, #hex / 2 - 1 do w8(at + j, tonumber(hex:sub(j * 2 + 1, j * 2 + 2), 16)) end
  end
  local places
  local function party_names()  -- every copy of the 21 characters' names in the progress object and on the heap
    local r8, r16, want, found = memory.readbyte, memory.readword, {}, {}
    for k = 0, 20 do
      local b = {}
      for j = 0, 15 do
        b[j + 1] = r8(r32(G_PTR) + 0x20668 + k * 0x194 + j)
        if b[j + 1] == 0 then break end
      end
      if #b > 2 then
        local key = b[1] + b[2] * 256
        want[key] = want[key] or {}
        table.insert(want[key], b)
      end
    end
    for a = r32(G_PTR), 0x0235fff0, 2 do
      for _, b in ipairs(want[r16(a)] or {}) do
        local same = true
        for j = 3, #b do same = same and r8(a + j - 1) == b[j] end
        if same then found[#found + 1] = a break end
      end
    end
    L.log("CYCLE names in " .. #found .. " places")
    return found
  end
  local function poke(kind, off, hex)
    if kind == "c" then
      local g, to = r32(G_PTR), tonumber(hex:sub(1, 8), 16)
      for j = 0, tonumber(hex:sub(9), 16) - 1 do w8(g + to + j, memory.readbyte(g + off + j)) end
      return
    end
    if kind == "n" then
      places = places or party_names()
      for _, a in ipairs(places) do write(a, hex) end
      return
    end
    if kind == "g" then return write(r32(G_PTR) + off, hex) end
    local o, n = r32(r32(M_PTR)), 0
    if kind == "s" then return write(o + off, hex) end
    for k = 0, U_MAX - 1 do
      local r = o + U_TAB + k * U_SIZE
      local u = r32(r)
      if u >= 0x02000000 and u < 0x02400000 and (kind == "u" or r32(r + U_MINE) ~= 1) then
        write(u + off, hex)
        n = n + 1
      end
    end
    if n == 0 then error("cycle.lua: no units in this scene") end
  end
  L.on_frame(function(n)
    local at = n - CYCLE_FROM
    if at < 0 then return end
    local i, step = math.floor(at / GAP) + 1, at % GAP
    if i > #rows then
      L.log("CYCLE END " .. #rows)
      rows = {}
      CYCLE_FROM = 1e9
      return L.stop()
    end
    if step == 0 then
      for kind, off, hex in rows[i].pokes:gmatch("(%a)%+(%x+)=(%x+)") do poke(kind, tonumber(off, 16), hex) end
    elseif step == 2 then
      for c, k in (CYCLE_KEYS or ""):gmatch("(%d+)%s+([^;%s]+)") do L.press(k, tonumber(c)) end
    elseif step == GAP - 1 then
      L.shot(rows[i].id .. ".png")
      for id in rows[i].id:gmatch("[^+]+") do L.log("TEXT " .. id .. " " .. n) end
    end
  end)
end
