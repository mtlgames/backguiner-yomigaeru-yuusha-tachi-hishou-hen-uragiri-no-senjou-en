-- Battle cheat for agent playtests: the player's units don't lose HP, every enemy falls to the first hit.
--   play.py SESSION --rom CUE --script tools/debug/cheat.lua
--   --var HARD=1 leaves the enemies alone, --var GOD=0 the player's units, --var CHEATLOG=1 logs the HP it finds.
-- Works on RAM only (unit records: docs/re/debug.md, Units). play.py starts it again on every step, so "don't lose HP"
-- means: never less than at the start of the step.

local mem = PCSX.getMemPtr()
local function u8(a) return mem[bit.band(a, 0x1FFFFF)] end
local function u16(a) return u8(a) + u8(a + 1) * 256 end
local function u32(a) return u16(a) + u16(a + 2) * 65536 end
local function w16(a, v)
  mem[bit.band(a, 0x1FFFFF)] = v % 256
  mem[bit.band(a + 1, 0x1FFFFF)] = math.floor(v / 256)
end

local HP = 0x22
local most = {}  -- HP address -> highest value seen
local logged = false

-- Only addresses that can be a unit record: before a battle the lists hold leftovers.
local function each(side, f)
  local count = u8(0x80081F56 + side)
  if count > 48 then return end
  for i = 0, count - 1 do
    local p = u32(0x800961D8 + side * 0xC0 + i * 4)
    if p >= 0x80060000 and p < 0x80200000 and p % 4 == 0 then f(p + HP, u16(p + HP)) end
  end
end

L.on_frame(function()
  if u32(0x8006CB60) ~= 0x09070501 then return end  -- the game is not in RAM yet
  local turn = u16(0x8007D968 + 0x83 * 2)
  if turn < 1 or turn > 500 then return end  -- not in a battle
  if CHEATLOG and not logged then
    logged = true
    for side = 0, 1 do
      local t = {}
      each(side, function(at, hp) t[#t + 1] = string.format("%08X=%d/syn%d", at, hp, u16(at + 2)) end)
      L.log("CHEAT side " .. side .. " turn " .. turn .. ": " .. table.concat(t, " "))
    end
  end
  if GOD ~= 0 then
    each(0, function(at, hp)
      if hp > 0 and hp < 10000 then
        if hp < (most[at] or 0) then w16(at, most[at]) else most[at] = hp end
      end
    end)
  end
  if not HARD then
    each(1, function(at, hp) if hp > 1 and hp < 10000 then w16(at, 1) end end)
  end
end)
