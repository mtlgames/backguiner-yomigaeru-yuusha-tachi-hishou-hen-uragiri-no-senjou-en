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
| 800963F0 | code (`CODE`), at most 0x2400 bytes |
| 800987F0 | font (`FONT`): 95 records of u8 advance, u8 "print reads it as a code", 12 u16 rows |
| 800991F0 | addresses of up to 768 strings (`PTRS`), then the strings |
| after them | subtitles, cards and credits of the movies (`tools/moviedata.py`), about 65,400 bytes; the EXE file ends here |
| after that | the heap, whose start is patched at 8004B91C |

The payload must end below 800AF800 (`LIMIT`); `engine.build` stops otherwise. It ends at 800AF000: 2 KB are left. More room, if a text
change needs it: fewer steps of strength in the cards (`moviedata.LEVELS`), fewer colours in the logo.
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

For the movies:

| Address | Original | Now |
|---|---|---|
| 80030A98 | `sprintf` of the movie's file name | the movie's number: finds its record; unpacks the first card |
| 8003057C | `DecDCTin` in the player's loop | a frame begins: finds what it shows, draws the letters into bitmaps, prepares the next card |
| 80030064 | the player's callback for a decoded strip | changes the strip before it goes to the screen |
| 80030B18 | the call after a movie (8005A798) | nothing is drawn any more |

`tests/test_hazards.py` checks all of the engine's code and the hooks for what the emulated CPU of the tests forgives and a
console does not: a register read right after its load, a multiplication within two instructions after `mflo`.

## Movies
`tools/asm/movies.asm`; data `tools/moviedata.py` (its docstring has the layout), from `movies/*.tsv` and the pictures in
`graphics/en/movies/`. The movie files are not touched (D17). The idea is the prequel's; the cards here lie on moving pictures.

- The player (80030394) has a frame decoded as 20 strips of 16 x 240 pixels, 3 bytes each, in two buffers in turn. The callback
  80030024 runs in the interrupt after each strip: it starts the next strip and sends the finished one to the screen. The hook
  comes before both, so the decoder never writes into a strip that is still being drawn on or sent.
- gp+0x400 (8006CC6C) is the number of the frame whose data was read last, from 1. While strips arrive it is already the next
  frame's; only at 8003057C is it the frame about to be decoded. The hook there takes it, minus 1.
- **Scratch memory:** the player takes its buffers (0x35A00 bytes, pointer 8006CC50) from the transient pool 80081938 {base, size,
  next, left}: 0x40000 bytes, the fifth chunk of the heap. `movie_begin` sets `left` to 0, so they always start at its front; the 0xA600
  bytes behind them are free during a movie (in all 41 nothing else is taken from the pool) and hold the unpacked card and the
  bitmaps of the letters. `movie_frame` draws nothing should the buffers ever lie elsewhere.
- **The CPU's fast memory** (1F800000, 1 KB), which no instruction of the game touches, holds the colour tables of a card.
- **The fill of a text card is bounded** (`LEAST`, `SPARE`; `movtext.behind()`): a pixel gets no brighter than it is and no darker
  than it was with all the white of the card's strength taken out, give or take 12 levels. Without it a fading card tears the
  picture into streaks although its letters are hardly there. A card's strength must not be under `--measure`'s: Japanese stays.
- **Cards** are packed (`moviedata.pack()`), and prepared one step a frame in the `GAP` = 6 frames before they come. Each has a layer
  that removes the Japanese and one with the English; `tests/test_movies.py` holds them against `movtext.shown()`. The logo of
  `MOV036` is the costly one: its colours are cut to 24, and to 32 for the Japanese one that is taken out.
- **Pace** (`tools/debug/movtour.py`, with `--rom` for the originals): of the 32 movies with text, 28 lose exactly as many frames
  as on the original discs (0 to 5). `MOV048` loses 5 (original 6), `MOV073` 11 (10), `MOV075` 8 (5) and `MOV036` 18 (4). In the two fades of the logo (1 s each) every other frame is lost; there
  the engine takes 1.8 million cycles a frame, 0.63 while the logo stands, and a frame has 2.26 with the decoder's work.
- Battle movies (`BTL.STR`) go through another caller and never get a record.
- `tools/debug/movshow.py` shows any frame in the emulated CPU, with its cost.

## Pictures
`tools/pictures.py` puts `graphics/en/WALL*.png` and the two composed screens (`redraw.COMPOSED`) into `WALL1`-`WALL3`. All four `WALL`
archives are read by one routine (8001F804), so a packed picture may be as large as the largest of them.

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
| prompt "The AI will do the attacking" (800360F0) | x 104 | x 116, beside the system menu |
| prompt "Wait without acting?" (80035CD0, 80035D48) | x 80, w 156 | x 100, w 124: between the two places of the unit menu |
| new game (800326C8, 8003276C) | x 64, w 96 and x 112, w 180 | both x 56, w 208, as on disc 3 |
| list of posters, op 1B in `TALK` 61 (`insert.LIST_WINDOWS`) | x 96, w 120 | x 72, w 176 |
| options (80032C4C, 80032C54) | x 124, w 72 | x 112, w 96 |
| page number of the save list | x 88, w 48 | x 80, w 56 |
| save list, chapter title (8002EA50) | after 第10話 | at 20, after `10.` |
| unit list, pilot column (8003D894, 8003D96C) | x 112 | x 96: units have 80 px, pilots 104 |
| weapon, its kind and "Ammo" (8003C4FC, 8003C53C, 8003C6B0) | x 180 | x 177: "Special Weapon" ends before the area at 256. The crossed-out figure left of it (8003C1C4): x 178 -> 175 |
| weapon, shots left (8003C73C) | x 208 | x 212: "Ammo" is 30 px |
| pilot page, the three skills (8003C9F0) | x 128, w 36 | x 124, w 48: "Shooting" is 45 px |
| pilot page, the numbers of the skills (8003CA98) | x 164 | x 169: their leading blank wiped the "g" of "Shooting" |
| pilot's profile (8003CCCC, 8003CCD4) | 3 lines of 16 | same window, 4 lines of 12 |
| status: LV and EXP, their bar (8003CFFC, 8003C0B0) | x 128, 184 | 140, 196: "Natsumi Midorikawa" in bold is 119 px |
| pop-ups over a unit (8003ADC8, 8003AE20, 8003AEDC, 8003AFAC, 80037EB0) | w 64-96 | 112 |
| a unit saved by a repair part (8003FFE8) | w 88 | 144 |
| battle messages and quotes (800425AC) | y 184, h 32: 2 lines of 16 | y 183, h 36: 3 lines of 12 |
| place and time on the maps (`TALK` 101-109) | preset 6: w 192 | preset 2, unused in the original: 288 (`insert.wider()`); also the long places in `insert.LONG_PLACES`. `fit.py` names any other. A narrower window over a wider one leaves its end on screen unless op 52 stands between them |
| names, op 1B (`insert.NAME_WINDOWS`) | w 84 | 112; the right one of the character introductions (`TALK` 46) starts 32 px further left. Two introductions show three figures: their plates are 72, 104 and 84 wide (`insert.TRIOS`) |

## Marker discs
`build.py --marker`: every line shows its own id and filler as wide as the Japanese (`tools/marker.py`).
- `tools/debug/regen.py --build marker` plays every scene and shows every string on them.
- `tools/debug/idcheck.py` finds the id of every string in its shot, pixel by pixel.
- `tools/debug/boxlog.py` lists the windows strings were drawn in (measured for `docs/boxes.tsv`); `--japanese` lists 2-byte
  characters that were still drawn: none, so no text is missing from `script/`.
