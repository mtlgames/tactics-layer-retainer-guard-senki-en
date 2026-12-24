-- swap.lua: gives an entry of the string pool another text before the game draws it. Run by swap.py.
--   PTR=address of the entry in the pool's table  AT=where the text goes  TEXT=[[hex bytes]]
L.on_frame(function(n)
  if n < 20 or n > 160 then return end
  for i = 0, #TEXT / 2 - 1 do memory.writebyte(AT + i, tonumber(TEXT:sub(2 * i + 1, 2 * i + 2), 16)) end
  memory.writebyte(AT + #TEXT / 2, 0)
  memory.writedword(PTR, AT)
end)
