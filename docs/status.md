# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build is next (phase 4, extract, passed 2026-12-23: `python -X utf8 tools/check.py
  test_extract`). `build.py` builds both discs; its `edits()` is still empty, so they equal the dumps.
- **Done:** phase 0 (setup). Phase 1: same engine as the prequel; archives, compression, scripts, text codes, fonts, name
  tables and EXE strings are documented in `docs/re/` and tested on these discs. Graphics-text survey: G1-G36 in
  `docs/re/graphics.md`. No earlier English patch was found (web search, 2026-12-23). Phase 2: `tools/debug/` reaches every stage,
  menu, battle screen, story scene and movie of both discs from a cold boot, shows any string in the game's own windows and edits
  saves (`docs/re/debug.md`). Its check, `tools/debug/regen.py`: 234 scenes, 9 edited saves, 5,532 strings, 6-30 minutes.
  Phase 3: all archives, 1,216 compressed blocks and both discs repack byte for byte, and files may grow and move: all 234
  scenes pass on discs where nearly every file had moved (`docs/re/archives.md`).
  Phase 4: all text is in `script/` (3,648 rows, 72,330 characters, `docs/script-format.md`), in the prequel's format; it encodes
  back to the original bytes, and scripts rebuild at any length (`tak.build`). The viewer takes its EXE strings from the extractor.
- **Worth knowing:** 2,432 of the 3,648 rows have the same Japanese as a translated row of the prequel: take the English over by
  matching the `jp` column in phase 6. About 28,000 characters are new (`docs/re/scripts.md`).
- **Next:** phase 5. Port the prequel's English engine (its commit cf86e7a is phase 5 alone; use its HEAD for the later fixes):
  `tools/asm/`, `tools/engine.py`, `font.py`, `insert.py`, `marker.py`, `fit.py`, `tools/debug/boxlog.py`, `docs/boxes.tsv`, and the engine codes
  of its `gametext.py`. Addresses: `tools/portmap.py`. New here: `$[` / `$]` cells, the half-cell space, the 6879-glyph font, the
  upgrade menu (ops 5F, 60) and the replay and new-game menus. The build must also add the name of `extract.MISSED_NAMES`.
- **Limits of the debug tool:** the prequel's story scenes and movies play from disc 3 only, so their text is seen in the string viewer
  and not in place. Character introductions 4, 13, 14, 16 and 17 are empty in the game. The disc change after stage 13 was not
  played through: one emulator run holds one disc.
- **For later phases:** script buffers are 0x5000 bytes and the pool chunk that holds them is full; chunk 2 has 0x294C0 spare
  bytes (candidate, `docs/re/archives.md`). `$[` / `$]` and the half-cell space are new text codes (`docs/re/text.md`).
- **Limits of the survey:** movie text on screen for under a second and very small lettering can have been missed; the marker tour
  of phase 5 is the second pass.
- **Open bugs:** none.
- **Waiting on the user:** (neither is blocking)
  - The game has a third disc, SLPS-01448, with a digest of the prequel. We have no dump. The patch covers discs 1 and 2; the
    menu entry for the digest can only ask for disc 3. If you own that disc, a dump would let us look at it.
  - The emulator window's keyboard input was not tried by hand; scripted input works. To test: run `tools/pcsx/pcsx-redux.exe`,
    open a disc and press start.
