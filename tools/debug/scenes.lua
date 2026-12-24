-- Scene table of warp.lua. Fields:
--   stage   stage the new game starts on (default 10, the first of this game; 1-9 are the prequel's)
--   code    event script bytes played instead of the chapter's story (docs/re/scripts.md); default: none, so the
--           stage's battle starts at once
--   expect  { TALK entry [, entry point] } that must be running for the scene to count as reached
--   ok      own check, ok(G, frame, frame of the last key); without expect and ok: the stage's battle has begun
--   shows   text that must be drawn after the last key: "exe:<address>", or "@<address>" of the code that draws it
--   setup   setup(G) at the warp; start(G) once, at the battle's turn 1; frame(G, n) every frame after the warp
--   patch   patch(G) with the other patches, before the game's code runs
--   quiet   the stage's own turn events are left out; turn: script bytes for its first turn instead
--   keys    "<frames to wait> <button>[*<frames held>];..." pressed after the warp
--   hold    frames from being reached to the end of a run that proves the scene (default 60)
--   wrong_disc  the disc check asks for disc 2 on disc 1
--   title / menu / newgame  stop at the title screen / title menu / new-game menu; opening: play the opening movie;
--           native: change no script
local S = {}

-- Event script assembler: op(code, arg, ...): a number is a byte, { n } a 16-bit word, { n, var = true }
-- the variable n, a string text (last argument).
local function op(code, ...)
  local args, out = { ... }, {}
  local n = #args
  local width = math.ceil(n / 8)
  local kinds, vars, body = 0, 0, {}
  for i, a in ipairs(args) do
    if type(a) == "table" and a.var then vars = vars + 2 ^ (width * 8 - i) end
    if type(a) == "number" then
      kinds = kinds + 2 ^ (width * 8 - i)
      body[#body + 1] = a
    elseif type(a) == "table" then
      body[#body + 1] = a[1] % 256
      body[#body + 1] = math.floor(a[1] / 256)
    else
      for c in a:gmatch(".") do body[#body + 1] = c:byte() end
      body[#body + 1] = 0
    end
  end
  local len = 4 + 2 * width + #body
  out = { code, n, len % 256, math.floor(len / 256) }
  for _, bits in ipairs({ vars, kinds }) do
    for i = width - 1, 0, -1 do out[#out + 1] = math.floor(bits / 256 ^ i) % 256 end
  end
  for _, b in ipairs(body) do out[#out + 1] = b end
  return out
end
local function join(...)
  local out = {}
  for _, ins in ipairs({ ... }) do for _, b in ipairs(ins) do out[#out + 1] = b end end
  return out
end
-- Joins instructions and ends in an endless wait, so a finished scene can't run on into the next one.
local function code(...)
  local out = join(...)
  local loop = 0x1000 + #out
  for _, b in ipairs(join(op(0x43, 60), op(0x02, { loop }))) do out[#out + 1] = b end
  return out
end
S.op, S.code = op, code

-- Stages 10-13 are on disc 1, 14-18 on disc 2 (8006C921, 8006C919).
for n = 1, 19 do
  S["stage" .. n] = { stage = n, hold = 130 }  -- the chapter card
  S["talk" .. n] = { stage = n, shows = "@02BA3C", hold = 150 }  -- the first line of the battle: a speaker name is drawn
  S["battle" .. n] = { stage = n, quiet = true, hold = 330 }
end
-- Stages with nobody speaking on turn 1: their first turn plays another event of the stage's script (an entry point),
-- or the turn event as on turn 2, or on 13 as in the turn that variable 6A names.
for n, entry in pairs({ [10] = 0x0C, [17] = 0x0C }) do
  S["talk" .. n].quiet, S["talk" .. n].turn = true, op(0x02, { entry })
end
for n, set in pairs({ [12] = { 0x83, 2 }, [13] = { 0x6A, 1 }, [15] = { 0x83, 2 }, [18] = { 0x83, 2 } }) do
  S["talk" .. n].quiet = true
  S["talk" .. n].turn = function(event) return join(op(0x0E, { set[1], var = true }, set[2]), op(0x02, { event })) end
end

-- The battle the menus are shown in: stage 10, the cursor on Kinglead at 1F,45. Two enemies beside it, both sides ready.
local base = S.battle10
local function boost(G)  -- full burning and synchro, 1 EXP short
  for _, u in ipairs(G.units(0)) do
    G.w16(u + 0x24, 2000); G.w16(u + 0x26, 100); G.w16(u + 0x28, 99)
  end
end
local function weak(G)
  boost(G)
  for _, u in ipairs(G.units(1)) do G.w16(u + 0x22, 1) end
end
local function place(n, x, y) return op(0x27, 1, n, x, y, 0x44, 4, 0, 0, 2, 0, 0, 0, 0, 0) end
local near = join(place(0x28, 0x1E, 0x45), place(0x29, 0x1F, 0x44), { 0 })
S.fight = { quiet = true, turn = near, start = boost }
S.kill = { quiet = true, turn = near, start = weak }
S.win = { quiet = true, start = function(G) G.set_flag(0x30B, true) end }
S.lose = { quiet = true, start = function(G) G.set_flag(0x30A, true) end }
S.equip = { code = code(op(0x36, 0x0B, 1, 2, 3, 4, 7)), shows = "exe:014514" }

-- Menus. A scene on top of another one: its fields plus the keys that go on from there and the string that proves it.
local function on(under, keys, shows, more)
  local s = {}
  for k, v in pairs(under) do s[k] = v end
  s.hold = nil
  s.keys = (under.keys and under.keys .. ";" or "") .. keys
  s.shows, s.ok, s.expect = shows, nil, nil
  for k, v in pairs(more or {}) do s[k] = v end
  return s
end
-- The lists show what the saves on the card have reached (8008190B): read 27, the last one, instead.
local function seen_all(G) G.w32(0x80033A90, 0x2405001B) end
local function after(frames)  -- no string to go by: this long after the last key
  return { ok = function(G, n, pressed) return pressed and n > pressed + frames end }
end
local function down(times, confirm)  -- cursor down, then circle
  return ("40 down;"):rep(times):gsub("^40", "60") .. (confirm or "60 circle")
end

S.title = { title = true, ok = function(G, n) return n > 1300 end }
S.menu = { menu = true, shows = "exe:0130FC" }
S.load = on(S.menu, "1200 circle", "exe:012B6C")
S.options = on(S.menu, "1200 down;60 circle", "exe:0130D4", { patch = seen_all })
S.events = on(S.options, "400 circle", "exe:013194")
S.songs = on(S.options, "400 down;60 circle", "exe:01317C")
S.chars = on(S.options, "400 down;40 down;60 circle", "exe:013160")
for name, pages in pairs({ events = 8, songs = 3, chars = 3 }) do
  local s = S[name]
  for i = 2, pages do
    s = on(s, i == 2 and "400 right" or "100 right", "exe:013150")
    S[name .. i] = s
  end
end
S.options_disc = on(S.events, "400 down;60 circle", "@023A24")  -- an event of the prequel: asks for disc 3
S.newgame = { newgame = true, shows = "exe:012F6C" }
S.newgame2 = on(S.newgame, "1400 down", "exe:012FD4")
S.newgame3 = on(S.newgame2, "60 down", "exe:013048")
S.digest_disc = on(S.newgame3, "60 circle", "@023A24")         -- the digest of the prequel: asks for disc 3
S.import = on(S.newgame2, "60 circle", "exe:012A2C")           -- goes on from a cleared save of the prequel: none here

S.equip_note = on(S.equip, "400 up;40 up", "exe:01452C")
S.equip_prompt = on(S.equip, "400 circle", "exe:014558")
S.unit_menu = on(base, "600 circle", "exe:014364")
S.unit_move = on(S.unit_menu, "100 circle", nil, after(30))
S.weapons = on(S.unit_menu, down(1), "exe:014230")
S.status = on(S.unit_menu, down(2), "exe:01433C")
S.status_weapons = on(S.status, "100 right", "exe:014230")
S.status_pilot = on(S.status, "100 left", "exe:0142C4")
S.unit_list = on(base, "600 triangle", "exe:014380")
S.system = on(base, "600 cross", "exe:014034")
S.save = on(S.system, down(2), "exe:012B6C")
S.saved = on(S.save, "400 circle*20", "exe:012758")  -- held: the screen misses short presses while it checks the card
S.config = on(S.system, down(3), "exe:013FE8")
S.config_sound = on(S.config, "60 circle", "exe:013EC8")
S.config_voice = on(S.config, down(1), "exe:013E98")
S.config_grid = on(S.config, down(2), "exe:013E6C")
S.config_window = on(S.config, down(3), "exe:013E3C")
S.config_level = on(S.config, down(4), "exe:013E18")
S.config_quit = on(S.config, down(5), "exe:013DEC")
S.ai_attack = on(S.system, "60 up;60 up;60 circle", "exe:014078")
S.wait = on(S.unit_menu, down(3), "exe:013DAC")  -- asked because the unit has not acted yet
-- The pop-ups over a unit: op 51 (side, unit, kind) shows the refills, a unit of kind 46 (P module) beside it is picked up.
for kind, name in ipairs({ "ammo", "hp", "synchro", "burning" }) do
  S["pop_" .. name] = { quiet = true, turn = join(op(0x51, 0, 1, kind), { 0 }), hold = 20,
                        shows = ({ "exe:014160", "exe:01416C", "exe:01417C", "exe:014188" })[kind] }
end
S.pop_hp.start = function(G) for _, u in ipairs(G.units(0)) do G.w16(u + 0x22, 100) end end  -- none at full HP
S.pop_item = on({ quiet = true, turn = join(op(0x27, 0, 0x28, 0x1F, 0x44, 46, 4, 0, 0, 2, 0, 0, 0, 0, 0), { 0 }) },
                "600 circle;" .. down(3) .. ";60 up;60 circle", "exe:06CAF0", { hold = 20 })
S.map = on(base, "600 start", nil, after(60))
S.enemy_turn = on(S.fight, "600 cross;60 up;60 circle", "exe:01491C", { hold = 40 })  -- an attack on several units
S.enemy_hit = on(S.enemy_turn, "", "exe:0145D8", { hold = 20 })
S.turn_over = on(S.fight, "", "exe:013D74", { hold = 40, frame = function(G)  -- turn 1000 is the last
  if G.u16(G.SCRIPT_NO) == 10 then G.w16(G.var(0x83), 1000) end
end })
S.end_turn = on(base, "", "exe:0140B8", { frame = function(G)  -- every unit has acted
  for _, u in ipairs(G.units(0)) do G.w8(u + 0x2A, bit.bor(G.u8(u + 0x2A), 2)) end
end })
local function goal_drawn(no)  -- the stage's script wrote text after the last key
  return { ok = function(G, _, pressed)
    for id, at in pairs(G.drawn) do
      if pressed and at >= pressed and id:sub(1, 4) == string.format("%03d:", no) then return true end
    end
    return false
  end }
end
S.objectives = on(base, "600 cross;" .. down(1), nil, goal_drawn(10))
for n = 7, 18 do  -- the same window for every stage, without its battle
  S["goal" .. n] = { code = code(op(0x44, 0), op(0x3A, 100, 1), op(0x0E, { 0x85, var = true }, n),
                     op(0x0E, { 0x83, var = true }, 1), op(0x05, n, 0xFA)), ok = goal_drawn(n).ok }
end
-- Stage 7 (of the prequel) after its rescue: a string the viewer can't show, as it writes both versions into one window
S.goal7_child = { code = S.goal7.code, ok = S.goal7.ok, frame = function(G) G.set_flag(398, true) end }

-- Attacks of stage 10's Kinglead on the enemy to the left: weapon list row, then the pointer.
local AIM = "60 left*12;20 down*6"
S.forecast = on(S.fight, "600 circle;60 down;60 circle;60 circle;" .. AIM, "exe:0148D4")
S.attack = on(S.forecast, "60 circle;120 circle", "exe:0146B4")
-- A string in a box that is on screen anyway ("swap" of warp.lua): what decides whether the game shows it is rare.
S.quote = on(S.forecast, "60 circle;120 circle", "exe:0104E4", { swap = { 0x800146B4, 0x800104E4 } })
S.weapon_note = on(S.unit_menu, "60 down;60 circle", "exe:0103A4", { swap = { 0x800141EC, 0x800103A4 } })
S.weapon_cost = on(S.equip, "", "exe:06CB1C", { swap = { 0x8006CB28, 0x8006CB1C } })
S.exp = on(S.forecast, "60 circle;120 circle", "exe:0145B0")
S.level_up = on(S.forecast, "60 circle;120 circle", "exe:0145BC")
S.destroy = on(S.kill, "600 circle;60 down;60 circle;60 circle;" .. AIM .. ";60 circle;120 circle", "exe:0145BC")

S.forecast_mind = on(S.forecast, "", "exe:0148BC", { swap = { 0x800148D4, 0x800148BC } })
-- Weapons nobody here carries: 10, Float Bombs, says how many can be let go; 7, Full Repair, saves a destroyed unit
local function carry(G, weapon)
  for _, u in ipairs(G.units(0)) do G.w8(G.u32(u) + 0x18, weapon); G.w8(u + 0x1C, 3) end
end
S.float_bombs = on(S.forecast, "", "exe:014908", { start = function(G) boost(G); carry(G, 10) end })
S.saved_unit = on(S.enemy_turn, "", "exe:0145E4", { hold = 20, frame = function(G)
  if not G.drawn["exe:01491C"] or G.drawn["exe:0145E4"] then return end  -- once the enemy has chosen its targets
  carry(G, 7)
  for _, u in ipairs(G.units(0)) do if G.u16(u + 0x22) > 1 and G.u16(u + 0x22) < 0x8000 then G.w16(u + 0x22, 1) end end
end })
S.repair = on(S.fight, "600 circle;60 down;60 circle;60 down;40 down;60 circle", "exe:0148E8")
S.repaired = on(S.repair, "60 circle;120 circle", "exe:0145BC")
-- The last two rows of the action menu: synchro, and burning, which is the Gainer change for four pilots from synchro 1200 on.
local ROW4 = "600 circle;60 down;60 circle;60 down;40 down;40 down"
local function charge(synchro)
  return function(G) for _, u in ipairs(G.units(0)) do G.w16(u + 0x24, synchro); G.w16(u + 0x26, 100) end end
end
S.synchro = on(S.fight, ROW4, "exe:014400", { start = charge(700) })  -- under 600 the units don't take orders
S.synchroed = on(S.synchro, "60 circle;120 circle", nil, after(120))
S.burning = on(S.fight, ROW4 .. ";40 down", "exe:014460", { start = charge(700) })
S.burnt = on(S.burning, "60 circle;120 circle", nil, after(120))
S.gainer = on(S.fight, ROW4 .. ";40 down", "exe:014424")
S.gainer_change = on(S.gainer, "60 circle;120 circle", nil, after(400))
-- The transformed hero's third weapon: a chant (one of the texts at 800146D0-80014850) is drawn before the attack.
S.chant = on(S.gainer_change, "1100 circle;60 down;40 down;60 circle;"  -- its menu opens by itself
                                 .. "150 left*16;30 up*10;90 circle;120 circle", nil, {
  hold = 150,
  frame = function(G) for _, u in ipairs(G.units(0)) do G.w16(u + 0x26, 100) end end,
  ok = function(G, _, pressed)
    for id, at in pairs(G.drawn) do
      if pressed and at >= pressed - 200 and id >= "exe:0146D0" and id <= "exe:014850" then return true end
    end
    return false
  end })

-- The prequel's leftovers and this game's own screens around the story: the upgrades (TALK 110, entry point = unit)
-- and "prepare for the next mission?" (TALK 67, 68).
for i = 0x0B, 0x15 do
  S[string.format("upgrade_%02x", i)] = { hold = 200, expect = { 110 },
    code = code(op(0x44, 0), op(0x3A, 100, 1), op(0x0E, { 0x87, var = true }, 9), op(0x05, 0x6E, i)) }  -- 87: P modules
end
S.prepare = { code = code(op(0x05, 67, 1)), expect = { 67 }, hold = 300 }
S.prepare2 = { stage = 14, code = code(op(0x05, 68, 1)), expect = { 68 }, hold = 300 }

S.opening = { title = true, opening = true, hold = 1, ok = function(G, n) return n > 1700 and not G.drawn["exe:01312C"] end }
S.disc_prompt = { native = true, wrong_disc = true, shows = "@023A24" }  -- disc 1: a new game asks for disc 2
S.save_clear = on(S.win, "2600 circle", "exe:012B6C")
S.saved_clear = on(S.save_clear, "500 circle*20", "exe:012758", { hold = 120 })
S.saved_list = on(S.saved_clear, "700 circle*20", "exe:012B3C", { hold = 60 })  -- the list again, now with a save in it
-- "Record the finished game?" comes after stage 18's story, the ending (scene s36_5b); a stage 19 has none to sit through.
S.record_end = { stage = 18, quiet = true, shows = "exe:013D40", start = function(G)
  G.set_flag(0x30B, true); G.w16(G.var(0x85), 19)
end }
S.retry = on(S.lose, "", "exe:013CD0")
S.record = on(S.win, "", "exe:013D1C")

-- Story scenes: every entry point of TALK 30-36, named as in the listing of tools/tak.py (s34_3d). 30-33 are the prequel's.
-- The stage only has to be one of the right disc: the check runs before the story.
local STORY = { [30] = "0a 14 1e 28 32 3c 46 50 5a 64 6e", [31] = "78 82 8c 96 a0 a1 aa b4 be bf c0 c1 c8",
                [32] = "d2 d3 d4 dc e6 f0 fa", [33] = "0a 14", [34] = "3d 3e 3f 40 41 47 51 52 53 5b 65 6f 79 83 8d",
                [35] = "33 3d 47 48 49 51 5b 65 6f 79", [36] = "1f 20 21 22 29 33 34 3d 47 51 5b" }
for no, entries in pairs(STORY) do
  for e in entries:gmatch("%x+") do
    S[string.format("s%d_%s", no, e)] = { stage = (no == 36 or no == 35 and tonumber(e, 16) > 0x3D) and 14 or 10, hold = 200,
                                          code = code(op(0x05, no, tonumber(e, 16))), expect = { no, tonumber(e, 16) } }
  end
end

-- The security guard looks at the pilots' discs: a branch on several flags (0C) that stayed behind when the text moved.
S.posters = { hold = 900, code = code(op(0x07, { 0x7D }), op(0x07, { 0x80 }), op(0x05, 61, 0xC9)), expect = { 61, 0xC9 },
              keys = "200 circle;200 circle;200 circle" }

-- Movies: the script stands right behind the play instruction (7 bytes) while one runs.
for n = 33, 75 do
  S[string.format("mov%02d", n)] = { stage = n > 53 and 14 or 10, hold = 300, code = code(op(0x2B, n)), ok = function(G)
    local _, no, pc = G.position()
    return no == 111 and pc == 0x1007
  end }
end

S.mov57.hold = 100  -- a short one: it ends 200 frames in

-- Character introductions (TALK 46). The options menu asks for disc 3 first. 4, 13, 14, 16 and 17 are empty: their
-- people come in the third game (stage 21 on in the list of the EXE, 80068B34), and the script shows Shin instead.
for n = 1, 26 do
  S[string.format("char%02d", n)] = { hold = 200, code = code(op(0x05, 46, n)), expect = { 46, n } }
end

-- Adventure mode: flag 30D on, variable 10F = the chapter's script (61-66), entry point 1; as TALK 111 does it.
local V10F = { 0x10F, var = true }
local function adventure(script, entry)
  return op(0x07, { 0x30D }), op(0x0E, V10F, script), op(0x04, V10F, entry)
end
local function seen_script(no)  -- it has run: it may call another, a story scene or a room, by the time of the shot
  local seen = false
  return function(G)
    local _, now = G.position()
    seen = seen or now == no
    return seen
  end
end
for n = 11, 16 do
  S["adv" .. n] = { stage = n, hold = 600, code = code(adventure(50 + n, 1)), ok = seen_script(50 + n) }
end
-- The rooms, from the developers' room menu (TALK 120, entry point 6E): TALK 111 loads the graphics, 101-109 the room.
for i, r in ipairs({ { 0xC8, 0xC9 }, { 0xC8, 0xC9 }, { 0xC8, 0xC9 }, { 0xC8, 0xC9 }, { 0xC8, 0xC9 }, { 0xC8, 0xCA },
                     { 0xD2, 0xC9 }, { 0xD2, 0xC9 }, { 0xD2, 0xC9 } }) do
  S["room" .. i] = { stage = i > 6 and 14 or 11, hold = 200, ok = seen_script(100 + i),
                     code = code(op(0x07, { 0x30D }), op(0x0E, V10F, i > 6 and 64 or 61),
                                 op(0x05, 0x6F, r[1]), op(0x06, 100 + i, r[2])) }
end
S.room_config = on(S.room1, "600 cross","exe:0100A0")  -- the settings have a heading here

if VIEW then S.view = dofile(ROOT .. "tools/debug/view.lua") end  -- one block of the string viewer (view.py)

return S
