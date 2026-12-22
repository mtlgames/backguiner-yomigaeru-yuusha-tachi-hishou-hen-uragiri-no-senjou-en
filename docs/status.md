# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool is next (phase 1, recon, passed 2026-12-23: `python -X utf8 tools/check.py test_formats test_survey`).
  No build yet.
- **Done:** phase 0 (setup). Phase 1: same engine as the prequel; archives, compression, scripts, text codes, fonts, name
  tables and EXE strings are documented in `docs/re/` and tested on these discs. Graphics-text survey: G1-G36 in
  `docs/re/graphics.md`. No earlier English patch was found (web search, 2026-12-23).
- **Worth knowing:** about 58 % of the script text is the prequel's to the byte, and so are 412 of 553 EXE strings: take the
  English over by matching strings in phase 6. About 28,000 characters are new (`docs/re/scripts.md`).
- **Next:** phase 2. Port the prequel's `tools/debug/` (warp, viewer, save editor, regen). `docs/re/debug.md` lists its addresses
  in this game; `tools/portmap.py` finds more. The title menu, the new-game menu and the stage loop have changed code, so read
  the listing before patching. New here: the upgrade screen (`TALK` file index 109), the save import from the prequel, the options
  menu's event, music and character lists.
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
