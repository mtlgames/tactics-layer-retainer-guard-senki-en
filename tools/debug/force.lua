-- force.lua: make a check in the game fail or pass, to see a screen that needs a broken card or a second console.
--   emu.py ROM --out DIR --debugger --script tools/debug/force.lua --var "FORCE=[[020a998c:r0=1]]"
-- FORCE: address:register=value (hex), several with ";". Each time the game is about to run the instruction at the address,
-- the register gets the value first. --debugger is needed: the fast core misses such hooks.
-- FROM=N   only from frame N on.
-- Known places (ov2, at boot with a blank save):
--   020a998c:r0=1   "could not write the data" (msgDataError)     020a99ac:r0=1   "could not read the data" (msgDataError)
for at, r, v in FORCE:gmatch("(%x+):(r%d+)=(%x+)") do
  L.on_exec(tonumber(at, 16), function()
    if L.frame and L.frame < (FROM or 0) then return end
    memory.setregister("arm9." .. r, tonumber(v, 16))
    L.log("FORCED " .. at .. " " .. r)
  end)
end
