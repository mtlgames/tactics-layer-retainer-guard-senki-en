-- drawlog.lua: logs every string the game draws and where. Load it beside warp.lua:
--   --script tools/debug/warp.lua --var "SCENE=[[party]]" --script tools/debug/drawlog.lua
-- drawlog.py runs many scenes with it and turns the logs into a table.
-- Log: "DRAW x y flags font canvas width height text", once per different line. The text is in hex, x and y are pixels in
-- the canvas, width and height are the canvas in tiles. Strings of fewer than 3 bytes are left out (typed letters).
-- The place: the NNS text canvas draws all strings but the name plates at 02037bc0. The hook sits one instruction later,
-- where pool tokens are already replaced by their string (asm/hooks.s) and six registers lie on the stack.
-- Name plates are not strings to the game: 020258ac loads them letter by letter. "PLATE caller text", logged where it copies
-- the name (0202595c); the caller is the return address of the plate object's own function, the key of PLATES in engine.py.
local r8, r32, reg = memory.readbyte, memory.readdword, memory.getregister
local seen = {}
local function s32(v) return v >= 0x80000000 and v - 0x100000000 or v end

-- once per run, but every time under humanqa (L.event), so text drawn again counts as read again
local function log(line)
  if L.event then
    L.event(line)
  elseif not seen[line] then
    seen[line] = true
    L.log(line)
  end
end

L.on_exec(0x0202595c, function()
  local at, sp, hex = reg("arm9.r1"), reg("arm9.r13"), {}
  if at < 0x01ff8000 or at >= 0x02800000 then return end
  for i = 0, 63 do
    local b = r8(at + i)
    if b == 0 then break end
    hex[#hex + 1] = string.format("%02x", b)
  end
  -- hooks.s reads the same two words after pushing nine registers (0x24 bytes)
  local caller = r32(sp + 0x128 - 0x24)
  if caller ~= 0x020258a4 then caller = r32(sp + 0x138 - 0x24) end
  local line = string.format("PLATE %08x %s", caller, table.concat(hex))
  if #hex > 0 then log(line) end
end)

L.on_exec(0x02037bc4, function()
  local canvas, sp = reg("arm9.r0"), reg("arm9.r13")
  local flags, at = r32(sp + 0x18), r32(sp + 0x1c)
  if at < 0x01ff8000 or at >= 0x02800000 then return end -- formatted strings lie on the stack, at 027exxxx
  local hex = {}
  for i = 0, 255 do
    local b = r8(at + i)
    if b == 0 then break end
    hex[#hex + 1] = string.format("%02x", b)
  end
  if #hex < 3 then return end
  local chars = r32(canvas)
  local line = string.format("DRAW %d %d %x %x %x %d %d %s", s32(reg("arm9.r1")), s32(reg("arm9.r2")), flags, r32(canvas + 4),
    r32(chars), r32(chars + 4), r32(chars + 8), table.concat(hex))
  log(line)
end)
