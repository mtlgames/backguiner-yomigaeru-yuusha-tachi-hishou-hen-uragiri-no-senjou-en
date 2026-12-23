# Discs, archives, compression, memory

Same engine as the prequel (Kakusei-hen). "As in the prequel" below means: tested again on these discs, same result; the
details are in that repo's file of the same name. `tools/portmap.py` finds where any prequel address lies here.

## Discs - verified (`tests/test_formats.py`)
- Both discs carry the same `DATA/`, `CV/` and executable (`SLPS_014.46` = `SLPS_014.47` byte for byte). They differ in
  `SYSTEM.CNF`, `DISK.ID` (`バックガイナー ACT.2 CD 1` / `CD 2`) and the movies: `MOV033`, `034`, `036`-`053` on disc 1,
  `033`, `034`, `054`-`073`, `075` on disc 2, `BTL.STR` on both.
- **A third disc exists and we don't have it.** Shops list the game as SLPS-01446 to 01448. The game's own text (EXE string
  80013048) says DISC 3 holds a digest of the prequel, without its movies. Script 42 opens `EV_ACT1\*.BPE`, files that are
  on neither disc: guess, they are on disc 3. On our discs the new-game option 覚醒編ダイジェスト版から始める can only ask for it.
- `tools/disc.py` unpacks both to `work/disc<N>/tree`.
- `disc.pack()` runs `mkpsxiso` on the unpacked tree; with no edits both images equal the dumps (`tests/test_identity_discs.py`).
- **Files may grow and move.** The EXE opens every file by name. On test discs with the EXE file 0x8000 bytes longer (zeros
  after its end, header unchanged) and `TALK.BPE` 0x3F800 longer, every script had a new offset and every file but `DISK.ID`
  and the EXE a new sector. All 234 debug scenes (movies, attacks and voices included) passed on them, and 222 proof shots
  equalled the original's to the pixel; of the other 12 the three that differed most were looked at: the same scene at
  another moment of an animation or fade (2026-12-23).
- Room: disc 1 has 313,786 sectors, disc 2 300,092; a 74-minute CD holds 333,000. So about 39 MB on disc 1.
- Voice clips: 800232E8 looks up `\CV\CV%3.3d.XA` once and keeps the first sector in a table at 8006F430 (u32 per number).

| File | Holds |
|---|---|
| `TALK.BPE` | event scripts: all story text (`scripts.md`) |
| `STATUS.BPE` | unit, pilot and weapon records with names (`text.md`) |
| `PARTS.BPE` | 0: 8x8 font, 1: 12x12 font, 2: 12x12 symbols, 3: small sprites |
| `BG`, `WALL0-3`, `WALL5`, `FACE`, `SPR0-4`, `EFF0-2`, `PILOT`, `MAP`, `ADV` (`.BPE`) | images (`graphics.md`); `WALL5` is new |
| `BGM.PAC`, `SE0-2.PAC` | sequences and sounds, uncompressed entries |
| `CV/*.XA` | voice clips: `CV001`-`CV029` (odd numbers), `CV031` (82 MB) is opened by story scenes on disc 2 (`s36_20`, `adv14`), `CV001` by battle scenes (`chant`) |
| `AMOV.BIN`, `BTL.BIN` | tables, no text |

No other file has text: every entry of `DATA/` was unpacked and searched for kana runs; the only hits outside `TALK` and
`STATUS` are pixels (`WALL0`, `3`, `5`).

## Archive and compression - verified
As in the prequel: `u32 count, u32 file size, count * (u32 offset, u32 size)`; `FACE.BPE` with an id in front; `WALL1`
entries 0-58 are archives themselves. `BPEver@` byte-pair blocks: all 1,216 expand to the size in their header, and
`bpe.compress()` gives back every one byte for byte. `bpe.pack()` rebuilds all 25 archives byte for byte (entries aligned to
0x800 or 4; not the archives inside `WALL1`). Both: `tests/test_identity.py`.
`TALK.BPE` has 127 entries, the most its table read can hold.

## Memory - verified by reading the code
- EXE loads at 80010000, size 0x5D000. Startup (8004B8CC) clears the BSS 8006CBB0-800963E0. $gp is 8006C86C.
- The heap runs from 800963E0 to the stack below 80200000. The game takes one 0x140000-byte block (80021B84) and cuts it
  into five 0x40000-byte chunks, chunk pointers at 8007D7A8.

| Buffer | Chunk | Size | Pointer |
|---|---|---|---|
| script A, script B (`TALK` entries) | 0 | 0x5000 each | 8006CE08, 8006CE0C |
| 8x8 font | 0 | 0x800 | 8006CDF4 |
| 12x12 font | 1 | 0x1E3B0 | 8006CE1C |
| symbols | 1 | 0x69C | 8006CD34 |

- **The largest script is 0x46FB bytes, so English will not fit 0x5000.** Unlike the prequel, chunk 0 is nearly full
  (0x3EF70 used). Chunk 2 uses only 0x16B40, which leaves 0x294C0 bytes: a candidate for larger script buffers, to be
  trap-filled first. About 0x29000 bytes of heap above the block are unused as well (candidate, as in the prequel,
  where the text engine lives there).

## Free space in the EXE - candidates, not proven
Zero runs: 8006AD3D (0x106B bytes), 8006C138 (0x420). They lie among data tables. New RAM (above) is the better route.
