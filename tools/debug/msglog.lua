-- msglog.lua: logs every dialogue line and choice as the game puts it up. Text for menus: drawlog.lua. Human QA loads both
-- and names the lines through tools/textcov.py:
--   humanqa.py play ROM --hook tools/debug/drawlog.lua --hook tools/debug/msglog.lua --text-convert tools/textcov.py:convert
-- Log: "MSG scenario line/line/line" and "ASK scenario answer/answer/..", the text in hex, codes such as @un> included.
-- The place: the run methods of the message (class 0206de80) and choice (0206d900) commands, entry 6 of their tables. r0 is
-- the command object, its text 64 bytes a line from +4 (docs/re/scenes.md). The scenario number is the story's: a hint only.
local r8, r32, reg = memory.readbyte, memory.readdword, memory.getregister
local MESSAGE, CHOICE, G_PTR, G_SCN = 0x0206de80, 0x0206d900, 0x0207ae9c, 0x518
local seen = {}

local function hook(at, class, tag, count)
  L.on_exec(at, function()
    local o = reg("arm9.r0")
    if o < 0x02000000 or o >= 0x02400000 or r32(o) ~= class then return end
    local lines = {}
    for i = 0, count - 1 do
      local hex = {}
      for j = 0, 63 do
        local b = r8(o + 4 + i * 64 + j)
        if b == 0 then break end
        hex[#hex + 1] = string.format("%02x", b)
      end
      lines[#lines + 1] = table.concat(hex)
    end
    local g = r32(G_PTR)
    local scn = g >= 0x02000000 and g < 0x02400000 and r32(g + G_SCN) or 0
    local line = string.format("%s %d %s", tag, scn, table.concat(lines, "/"))
    if L.event then
      L.event(line) -- under humanqa: every time, so a line shown again counts as read again
    elseif not seen[line] then
      seen[line] = true
      L.log(line)
    end
  end)
end

hook(0x0202cc10, MESSAGE, "MSG", 3)
hook(0x0202b878, CHOICE, "ASK", 5)
