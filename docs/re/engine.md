# The English text engine

Code `tools/asm/engine.asm` (armips), builder `tools/engine.py`, font `tools/font.py`, inserter `tools/insert.py`: the prequel's
engine at this game's addresses. Proven by `tests/test_engine.py` (the built EXE's own routines in an emulated CPU) and by the
marker discs (below). How the game itself draws text: `text.md`.

## What it does
- **Proportional 12 px font** for English, cut from the game's own full-width Latin letters (the same glyphs as the prequel's).
  Any x, not only even ones. Letters are 2-10 px wide, digits all 7 px, a space 4 px (`font.widths()`); bold is one pixel more a letter.
- **Which font:** a string with a lowercase letter starts in the new font; any other string is drawn as the game always did.
  So untranslated Japanese and number formats need no change. `gametext.english()` adds `[vwf]` to lines without lowercase
  (`OK`, `HP %d`), so in `script/` a line gets the new font unless it says `[mono]`.
- **The 8 px font** (`[mono]`) has capitals, digits and half-width kana only. Windows with 8 px lines need it (unit list, LV/EXP).
- **Codes** 01-04, which the original text never has: `script-format.md`, `[vwf] [mono] [x:N] [str:N]`. An argument byte is
  0x60 + 5 bits, so no routine takes it for a character of its own (`%`, `@`, `_`, 0, the lead of a 2-byte character).
- **EXE strings stay at their address.** The original string is overwritten with the 3-byte code `[str:N]` and the text is in a
  table in new RAM. No reference is patched. `STATUS.BPE` names of up to 16 bytes (weapons: 8, as the unit menu copies four of
  them into one `%s`) stay in their record; a longer one becomes `[str:N]` too. An inserted string can't insert another one.
- **The parts of the save titles** (完結編, ひしょう編, 覚醒編) are drawn by the console, which knows no codes: `insert.TITLE_PARTS`
  moves their three pointers (80068544) to full-width text in the payload. `insert.titles()` checks the longest title, 64 bytes.
- **Numbers that scripts print** (op 34, format at 8006C9AC) use the proportional font.
- **Typing** (script op 58): a letter waits 3/8 of the frames the game waits for a Japanese character.
- A space of the game's own font is 6 px in windows with 12 px cells and 8 px in those with 8 px cells or after `[half]`.
- `printf` has a buffer of 0x400 bytes instead of 0x100. A `%s` still takes at most 0x50 bytes, and `sprintf` callers have small
  buffers of their own (`fit.BYTES`). A line of the upgrade list takes 61 bytes (`fit.UPGRADE_LINE`).

## Memory
| Address | Content |
|---|---|
| 800963E0 | end of the BSS; start of the heap in the original |
| 800963F0 | code (`CODE`), at most 0x1800 bytes |
| 80097BF0 | font (`FONT`): 95 records of u8 advance, u8 "print reads it as a code", 12 u16 rows |
| 800985F0 | addresses of the strings (`PTRS`), then the strings |
| after them | the heap, whose start is patched at 8004B91C |

The payload must end below 800AF800 (`LIMIT`); `engine.build` stops otherwise. The marker discs end at about 8009E000, so about
70 KB are left; the prequel's subtitles and cards of the movies took 48,600 bytes and a drawing buffer of 0x2800.
`warp.lua` uses 801F0000-801F3FFF. The boot is a few frames longer.

**Script buffers** (two, for the running event scripts) are 0x5800 bytes instead of 0x5000: 80021C4C. That fills pool chunk 0 to
0x3FF70 of 0x40000. The 0x1000 bytes it takes at the end of the chunk were 0 in the savestates of all 240 scenes of the
originals, and all scenes run on the marker discs, where they are in use. The largest Japanese script has 0x46FB bytes and the
prequel's grew by 8-15% in English. `insert.talk()` stops the build if one is larger. Chunk 2 is **not** free, although only
0x16B40 bytes of it are allotted: op 5E (80020D00) unpacks picture archives into it.

## Hooks
| Address | Original | Now |
|---|---|---|
| 80025CB8 | `print(window, string)` | looks through the string for the font first |
| 80025CE0 | head of its loop | codes 01-04 and proportional letters; everything else goes back to the game |
| 80026068, 8002658C | calls of `putchar` | round the pen to an even x first: the game can't draw at odd ones |
| 80026448 | `printf` | same, larger buffer |
| 800208D4 | `vsprintf` | a format that is `[str:N]` is looked up first |
| 80027918, 80027A80, 80027CC8 | `strcpy` in the three menus (plain, op 5F, op 60) | copies inserted strings in, because a menu splits its text at `@` itself |
| 800264F8, 8002663C | `message` | font choice; proportional letters are typed one by one |

Hooks at the start of a function are `j new; nop`, so `warp.lua` can still move those two instructions into its log stub.

For the movies (phase 7), the prequel's hooks are at: 80030A98, 8003057C, 80030064, 80030B18; frame counter 8006CC6C (gp+0x400),
the call after a movie 8005A798. Mapped by comparing the code, not used yet.

## Wider windows
Windows are drawn into a layer (80080120) that stays until something erases it: 80024728 fills a rectangle (layer, x, y, w, h,
colour; 0 = see-through), 800241F4 the whole layer. So a window that got wider also needs a wider eraser: `plate_clear` before a
speaker's name, op 52 after a name under a portrait. Presets (op 1A): 12 bytes each from 800681B0: x, y, w, h, 1, 1.

Sizes are constants in the code. Changed so that full words and names fit; the frame is 8 px larger on each side.

| Window | Original | English |
|---|---|---|
| speaker's name (`plate_width`) | w 96 | 96, or the name's width rounded up to 4 if that is more (at most 116) |
| unit menu (80035C3C) | x 32 or 264, w 24 | x 32 or 240, w 48 |
| system menu (8003604C) | w 60 | 72 |
| new game (800326C8, 8003276C) | x 64, w 96 and x 112, w 180 | both x 56, w 208, as on disc 3 |
| save list, the three slots (8002E92C) | w 152 | 156 |
| list of posters, op 1B in `TALK` 61 (`insert.LIST_WINDOWS`) | x 96, w 120 | x 72, w 176 |
| options (80032C4C, 80032C54) | x 124, w 72 | x 112, w 96 |
| page number of the save list | x 88, w 48 | x 80, w 56 |
| save list, chapter title (8002EA50) | after 第10話 | at 20, after `10.` |
| unit list, pilot column (8003D894, 8003D96C) | x 112 | x 96: units have 80 px, pilots 104 |
| weapon, shots left (8003C73C) | x 208 | x 212: "Ammo" is 30 px |
| pilot page, the three skills (8003C9F0) | x 128, w 36 | x 124, w 48: "Shooting" is 45 px |
| pilot page, the numbers of the skills (8003CA98) | x 164 | x 169: their leading blank wiped the "g" of "Shooting" |
| pilot's profile (8003CCCC, 8003CCD4) | 3 lines of 16 | same window, 4 lines of 12 |
| status: LV and EXP, their bar (8003CFFC, 8003C0B0) | x 128, 184 | 140, 196: "Natsumi Midorikawa" in bold is 119 px |
| pop-ups over a unit (8003ADC8, 8003AE20, 8003AEDC, 8003AFAC, 80037EB0) | w 64-96 | 112 |
| a unit saved by a repair part (8003FFE8) | w 88 | 144 |
| battle messages and quotes (800425AC) | y 184, h 32: 2 lines of 16 | y 183, h 36: 3 lines of 12 |
| place and time on the maps (`TALK` 101-109) | preset 6: w 192 | preset 2, unused in the original: 288 (`insert.wider()`); also the long places in `insert.LONG_PLACES`. `fit.py` names any other. A narrower window over a wider one leaves its end on screen unless op 52 stands between them |
| names, op 1B (`insert.NAME_WINDOWS`) | w 84 | 112; the right one of the character introductions (`TALK` 46) starts 32 px further left |

## Marker discs
`build.py --marker`: every line shows its own id and filler as wide as the Japanese (`tools/marker.py`).
- `tools/debug/regen.py --build marker` plays every scene and shows every string on them.
- `tools/debug/idcheck.py` finds the id of every string in its shot, pixel by pixel.
- `tools/debug/boxlog.py` lists the windows strings were drawn in (measured for `docs/boxes.tsv`); `--japanese` lists 2-byte
  characters that were still drawn: none, so no text is missing from `script/`.
