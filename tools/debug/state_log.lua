-- state_log.lua: log the scene manager and the progress fields each time one changes (recon, no effect on the game).
--   emu.py ROM --out DIR --script tools/debug/state_log.lua --route tools/routes/new_game.txt --mash 20 --frames 20000
-- Fields: docs/re/scenes.md.
local G_PTR, M_PTR = 0x0207ae9c, 0x0207aea0
local r32, r16, r8 = memory.readdword, memory.readword, memory.readbyte

local last
L.on_frame(function(n)
  local g, m = r32(G_PTR), r32(M_PTR)
  if g < 0x02000000 or g >= 0x02400000 or m < 0x02000000 or m >= 0x02400000 then return end
  local s = string.format("scene=%d next=%d scenario=%d stage=%d e51e=%d e520=%d f54=%d f58=%d f5c=%d f60=%d f64=%d",
    r32(m + 4), r32(m + 8), r32(g + 0x518), r8(g + 0x51c), r16(g + 0x51e), r16(g + 0x520),
    r32(g + 0x23f54), r32(g + 0x23f58), r32(g + 0x23f5c), r32(g + 0x23f60), r32(g + 0x23f64))
  local fl = {}
  for i = 0, 255 do
    local v = r8(g + 0x418 + i)
    if v ~= 0 then fl[#fl + 1] = i .. "=" .. v end
  end
  s = s .. " flags " .. table.concat(fl, ",")
  if s ~= last then
    L.log(string.format("%d G=%08x M=%08x obj=%08x %s", n, g, m, r32(m), s))
    last = s
  end
end)
