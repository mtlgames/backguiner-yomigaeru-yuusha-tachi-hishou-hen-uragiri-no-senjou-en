# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator is next (phase 7, insert, fit, check, passed 2026-12-23: `python -X utf8 tools/check.py`, 1.5 minutes).
- **Done:** phase 0 (setup). Phase 1: same engine as the prequel; archives, compression, scripts, text codes, fonts, name
  tables and EXE strings are documented in `docs/re/` and tested on these discs. Phase 2: `tools/debug/` reaches every stage,
  menu, battle screen, story scene and movie of both discs from a cold boot, shows any string in the game's own windows and edits
  saves (`docs/re/debug.md`). Its check, `tools/debug/regen.py`: 244 scenes, 9 edited saves, 5,532 strings, 6-30 minutes.
  Phase 3: all archives, compressed blocks and both discs repack byte for byte, and files may grow and move.
  Phase 4: all text is in `script/` (`docs/script-format.md`). Phase 5: the prequel's English engine runs here (`docs/re/engine.md`).
  Phase 6: 3,590 of the 3,648 rows are English and on the discs `build.py` makes; the 58 others are debug menus and pure numbers.
  Phase 7: pictures, subtitles, movie cards and credits are on the discs (`docs/re/engine.md` §Movies, §Pictures), `docs/polish.md` is
  settled. Tests compare the built discs with the originals: only what should differ does. Played on the English discs: every scene,
  save and string (`regen.py --build en`), all 32 movies with text (`movtour.py`), both boots.
- **Next, phase 8:** QA in the emulator with independent verdicts. Shots to start from: `work/states/en1`, `en2` (scenes), `work/qa/movies/`
  (a sheet per movie), `work/qa/bootshots/` (publisher card). They come from the last build or the one before it, which differs only in the
  credits' first frames.
  - After any text change `python -X utf8 tools/storypass.py` has the changed chapters read again by the review agent.
  - Only 2 KB are left for more text in the executable; how to get more: `docs/re/engine.md` §Memory.
- **Known limit:** in the opening, every other frame of the logo's two fades (about 1 s each) is left out in the emulator (D20). Not tried on a
  real console, like everything here.
- **Disc 3:** translated in its own repo at the same time (D15). Shared text must stay equal: change it in both. To change there:
  - `exe:012368`, Suzune's profile, has "priestess" for 神子; the glossary's word is "shrine maiden", as here.
  - New here since phase 7: `exe:0141F8`, `exe:011260`, `exe:0120A8`, `034:3120`, `034:3a50`, `062:0793`, `065:1474`, `065:23c6`, as far as
    disc 3 shows them.
- **Limits of the subtitles:** transcribed by machine in several passes and checked against the frames, not by a native listener. Least sure:
  "Humanion" (`MOV053`), "Breet" (`MOV066`), Grobex's muttering and the line after it (`MOV062`, 24-46 s), who speaks in `MOV048` at 56 s.
- **Limits of the debug tool:** the prequel's story scenes and movies play from disc 3 only, so their text is seen in the string viewer
  and not in place. Character introductions 4, 13, 14, 16 and 17 are empty in the game. The disc change after stage 13 was not
  played through: one emulator run holds one disc.
- **Limits of the survey:** movie text on screen for under a second and very small lettering can have been missed. The marker
  discs only prove that no Japanese is drawn as text; pictures and movies are not covered by that.
- **Open bugs:** none.
- **Waiting on the user:** (not blocking)
  - The emulator window's keyboard input was not tried by hand; scripted input works. To test: run `tools/pcsx/pcsx-redux.exe`,
    open a disc and press start.
