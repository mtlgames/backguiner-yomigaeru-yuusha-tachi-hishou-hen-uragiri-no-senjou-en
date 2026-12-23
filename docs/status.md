# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate is next (phase 5, engine and marker build, passed 2026-12-23: `python -X utf8 tools/fit.py`).
- **Done:** phase 0 (setup). Phase 1: same engine as the prequel; archives, compression, scripts, text codes, fonts, name
  tables and EXE strings are documented in `docs/re/` and tested on these discs. Graphics-text survey: G1-G36 in
  `docs/re/graphics.md`. No earlier English patch was found (web search, 2026-12-23). Phase 2: `tools/debug/` reaches every stage,
  menu, battle screen, story scene and movie of both discs from a cold boot, shows any string in the game's own windows and edits
  saves (`docs/re/debug.md`). Its check, `tools/debug/regen.py`: 244 scenes, 9 edited saves, 5,532 strings, 6-30 minutes.
  Phase 3: all archives, 1,216 compressed blocks and both discs repack byte for byte, and files may grow and move.
  Phase 4: all text is in `script/` (3,648 rows, 72,330 characters, `docs/script-format.md`), in the prequel's format.
  Phase 5: the prequel's English engine runs here (`docs/re/engine.md`): proportional font, wider windows, larger script buffers.
  `build.py` puts every filled `en` cell of `script/` on the discs; rows without English stay Japanese, so a half-translated
  game builds and runs. On the marker discs all 5,526 strings show their id, no Japanese is drawn, and all scenes and saves
  pass. `docs/boxes.tsv` has each text group's window with a shot; `tools/fit.py` checks every English line against it.
- **Next:** phase 6. 2,432 of the 3,648 rows have the same Japanese as a translated row of the prequel: take the English over by
  matching the `jp` column, then run `fit.py` on it. About 28,000 characters are new (`docs/re/scripts.md`). Copy the prequel's
  `tools/batches.py`, briefs and glossary (D10). Graphics rows G1-G36 are redrawn beside the script batches.
- **To know for phase 6:**
  - The columns of some screens differ from the prequel's: the pilot page's stats have 92 px, not 176, so their `[x:N]` codes need
    new numbers ("Synchro Limit" at 0, its value at 76); the three skills are one string now. `docs/boxes.tsv` has notes.
  - "PUSH START BUTTON" starts at x 56: centre it with `[x:N]`. "Kills" needs `[x:17]` as in the prequel, for long pilot names.
  - The save title is put together from parts (`insert.titles()` checks it): at most 32 full-width characters.
  - `fit.py` names places too long for their window in a script: add their op 1A to `insert.LONG_PLACES`.
- **For phase 7:** movie subtitles need about 60 KB of the 70 KB left for the engine's payload; the hook addresses are in
  `docs/re/engine.md` §Hooks.
- **Limits of the debug tool:** the prequel's story scenes and movies play from disc 3 only, so their text is seen in the string viewer
  and not in place. Character introductions 4, 13, 14, 16 and 17 are empty in the game. The disc change after stage 13 was not
  played through: one emulator run holds one disc.
- **Limits of the survey:** movie text on screen for under a second and very small lettering can have been missed. The marker
  discs only prove that no Japanese is drawn as text; pictures and movies are not covered by that.
- **Open bugs:** none.
- **Waiting on the user:** (neither is blocking)
  - The game has a third disc, SLPS-01448, with a digest of the prequel. We have no dump. The patch covers discs 1 and 2; the
    menu entry for the digest can only ask for disc 3. If you own that disc, a dump would let us look at it.
  - The emulator window's keyboard input was not tried by hand; scripted input works. To test: run `tools/pcsx/pcsx-redux.exe`,
    open a disc and press start.
