# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| `archives.md` | disc contents, the missing third disc, archives, compression, memory buffers, free space | verified; free space is candidates only |
| `text.md` | text drawing, control codes, fonts, EXE strings and their tables, `STATUS.BPE` names | verified |
| `engine.md` | the English text engine: font, codes, memory map, hooks, changed windows, marker discs | verified by `tests/test_engine.py` and the marker discs |
| `scripts.md` | `TALK.BPE` event scripts: format, text opcodes, branch offsets, what the prequel already has | verified |
| `graphics.md` | image formats and the graphics-text survey (G1-G36) | verified; survey limits listed there |
| `debug.md` | the debug tool (scenes, string viewer, save editor), game flow, addresses, saves | verified by `tools/debug/regen.py` |

Tools: `tools/disc.py` (unpack discs), `tools/extract.py` and `tools/gametext.py` (text to `script/`, `docs/script-format.md`), `tools/bpe.py`, `tools/tak.py`, `tools/gfx.py`, `tools/movies.py`, `tools/moviesheets.py`,
`tools/exedis.py` (annotated listing), `tools/exerefs.py` (who refers to an EXE address), `tools/portmap.py` (prequel address ->
this game's), `tools/debug/charlog.lua` + `readlog.py` (log drawn text).
