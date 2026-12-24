-- spritelog.lua: which code gives a sprite its picture and its place. Load it beside warp.lua, with --debugger:
--   --debugger --script tools/debug/warp.lua --var "SCENE=[[party]]" --script tools/debug/spritelog.lua
-- Log, once per different line: "CELL object cell caller" (0201ad4c and 0201ae98, r0 = sprite object, r1 = cell number) and
-- "PLACE object x y caller" (0201ac7c, r1 and r2 = pixels). The cell numbers are those of docs/re/graphics.tsv.
local reg = memory.getregister
local seen = {}
local function log(line)
  if not seen[line] then
    seen[line] = true
    L.log(line)
  end
end
local function s32(v) return v >= 0x80000000 and v - 0x100000000 or v end
local function cell()
  log(string.format("CELL %08x %d %08x", reg("arm9.r0"), s32(reg("arm9.r1")), reg("arm9.r14")))
end
L.on_exec(0x0201ad4c, cell)
L.on_exec(0x0201ae98, cell)
L.on_exec(0x0201ac7c, function()
  log(string.format("PLACE %08x %d %d %08x", reg("arm9.r0"), s32(reg("arm9.r1")), s32(reg("arm9.r2")), reg("arm9.r14")))
end)
