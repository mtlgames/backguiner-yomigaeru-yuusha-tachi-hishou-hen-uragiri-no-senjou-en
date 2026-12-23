# Text engine, fonts, strings outside the scripts

Encoding: **Shift-JIS**, zero-terminated, plus half-width katakana (A1-DF) and ASCII. Verified with
`tools/debug/charlog.lua` (hooks both routines below; read a log with `tools/debug/readlog.py`): the title menu, the
new-game menu and the disc-change prompt were logged as drawn, in 12 px cells (`work/qa/new2_1`, `new2_2`).

## Drawing
- `print(window, string)` 80025CB8: 81-9F and E0-FC start a 2-byte character; every other byte 20-7D goes through a jump
  table at 800124AC. `putchar(window, code)` 80025884 draws one character. Other routines: `portmap.py` on the
  prequel's addresses (`debug.md` has the ones the warp needs).

| Byte | Meaning (verified: same 14 special bytes and handlers as in the prequel) |
|---|---|
| `@` | new line |
| space | moves the pen. **Changed:** inside `{ }` a cell; after `[` 8 px; else, in a window whose cell isn't 8 px, two spaces are one cell and a single space half a cell |
| `#x` | text colour, x = 0-9 A-F (`#F` is the usual reset) |
| `$x` | `$C` clears the window, `$R` homes the pen, `$A` column 0, `$K` / `$L` clear to the end of the line / the line, `$Bx`, `$Sx` colours, `$Tx` typing sound. **New:** `$[` sets the window's cell to 16 px, `$]` to 12 px (read in the code at 80025F0C; `$[環境設定` uses it) |
| `[` `]` | flag 0x8000 on / off: spaces are 8 px |
| `{` `}` | flag 0x4000 on / off: digits are drawn full-width |
| `<` `>` | flag 0x1000 on / off (use not known) |
| `,` | wait 30 ticks or a button |
| `_` | wait for the button (ends a message) |
| `&x` | draws x literally |
| other ASCII | drawn as an 8x8 glyph; digits full-width when the flag is on |

## Fonts - verified (sizes in `tests/test_formats.py`, lookup read at 80023D60)
- 8 px: `PARTS` 0, 256 x 8 bytes, 1bpp.
- 12 px: `PARTS` 1, 6879 x 18 bytes, 1bpp packed 12x12. **Twice the prequel's: JIS level 1 and 2** (range tables 80067700,
  8006774C, 800677CC). Codes EB9F-EBFC use the 80 symbols of `PARTS` 2.
- 16 px: BIOS ROM.
- Advance is the cell width; there is no width table.

## Strings in the EXE - verified by scan and `tools/exerefs.py`
- 80010000-80014990: menus, battle quotes, profiles, event and music titles, memory card, save import from the prequel.
- 8006C8E4-8006CB70 (small data): attack shouts, 飛翔編 / 覚醒編 / 完結編, short names, `ロード`, `セーブ`, `必要BP`.
- Half-width katakana strings sit in the same ranges: a kana-only scan misses them.
- 600 strings (`script/exe.tsv`). `tools/extract.py` lists every other byte range of both areas with what it is. Four strings
  stand right behind a table without a zero between: `コンバート` 80012A20, `回復力%4d` 800141C8, `精神集中して…` 800143A4,
  `完結編` 8006C900.
- Every string has a reference (`tests/test_extract.py`): pointer words, `lui` pairs, or an `addiu` whose `lui`
  is far away, which `exerefs.py` misses: 800238C4 (string 80010288), 8002DB04 (8001299C), 8002ED2C (80012C70), 80032880
  (80013048), 8003E1E0 (800144B8), 8003F0FC (80014558), 8003F104 (80014574), 80041724 (8006CB68). None points into the
  middle of a string, so any string can be relocated once each of its references is patched.
- Sentences drawn from pieces: `メモリーカード差込口１` + `の…` / `に…`, a name + `の攻撃`, `%s獲得`, `%sで回復`, `バックガイナー%s　データ%s：`.
- Not text: `BISLPS-01446`, `BISLPS-01217` (the prequel's saves), the `DATA\...` names, `バックガイナー ACT.2` (compared with
  `DISK.ID`), `ﾊﾞｯｸｶﾞｲﾅｰ  CELL`.

| Pointer table | Holds |
|---|---|
| 80067860, 80068544 | the three parts of the series |
| 800678CC-800681AC | weapon notes, chapter titles, battle quotes (from 80067958), attack shouts (from 80067E78), profiles |
| 800686F0 | セーブ, ロード, コンバート |
| 800687DC, 800687F8, 80068A68, 80068B38 | options: questions, 77 event titles, 25 music titles, 26 character names |
| 80068C0C | settings: help and choices |
| 80069584-800695EC | chants, 8 bytes a weapon |

## Who says a line - verified (the labels in `script/exe.tsv` agree with the lines)
Pilot record byte 0x29 picks the quote set, 0x2A the shouts and the profile. As in the prequel, at other addresses:

| Table | Layout |
|---|---|
| 80067958 battle quotes | 27 sets of 6 `{u32 voice length, pointer}`: light, more, heavy damage, can't move, withdraws, special attack. Value v uses set v - 1, a transformed hero set v; sets 25 and 26 are nameless soldiers (guess: from their wording) |
| 80067E78 attack shouts | 23 sets of 8 pointers: 4 attacks, 4 when transformed |
| 80068154 profiles | pointer by value 0x2A (1-22); 0, 4, 13 and 14 = none |
| 8006951C chants | 8 bytes per weapon record (weapons 13-26), pointer first |
| 800678CC / 800678EC | weapon notes / chapter titles 1-18 |

## Names in `STATUS.BPE` - verified (`tests/test_formats.py`)
Record sizes as in the prequel; the name is the first 17 bytes (16 + zero), the record's own number is at 0x11.

| Entry | Record | Records | Content |
|---|---|---|---|
| 0 | 34 bytes | 111 | units (mecha, enemies) |
| 1 | 50 bytes | 62 | pilots |
| 2 | 32 bytes | 180 | weapons and items |
