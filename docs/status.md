# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert is next (phase 6, translation, passed 2026-12-23, its review's findings fixed the same day:
  `python -X utf8 tools/phase6.py`).
- **Done:** phase 0 (setup). Phase 1: same engine as the prequel; archives, compression, scripts, text codes, fonts, name
  tables and EXE strings are documented in `docs/re/` and tested on these discs. Phase 2: `tools/debug/` reaches every stage,
  menu, battle screen, story scene and movie of both discs from a cold boot, shows any string in the game's own windows and edits
  saves (`docs/re/debug.md`). Its check, `tools/debug/regen.py`: 244 scenes, 9 edited saves, 5,532 strings, 6-30 minutes.
  Phase 3: all archives, compressed blocks and both discs repack byte for byte, and files may grow and move.
  Phase 4: all text is in `script/` (`docs/script-format.md`). Phase 5: the prequel's English engine runs here (`docs/re/engine.md`).
  Phase 6: 3,590 of the 3,648 rows are English and on the discs `build.py` makes; the 58 others are debug menus and pure numbers.
  All pictures are redrawn, and subtitles, cards and credits of the movies are written, but not on the discs yet.
- **Next, phase 7:** put the pictures and the movie text on the discs. The prequel's repo has working code for all of it
  (`tools/moviedata.py`, the movie hooks in `tools/asm/`, its `docs/re/engine.md`); take it over and prove it here.
  - Pictures: `graphics/en/WALL1_*.png` and `WALL2_*.png`; `WALL3_0` and `WALL3_59` are composed from the player's disc by
    `tools/redraw.py` (`COMPOSED`). The logos, the upgrade headings and "mission preparation" are still Japanese in the build.
  - Movies: `movies/subs.tsv` (369 subtitles), `movies/cards.tsv` with `graphics/en/movies/` (18 cards in `MOV036`, `064`, `066`, `073`,
    `075`; ways and columns explained in `tools/movtext.py`), `movies/credits.tsv` (160 lines for `MOV073`) with `movies/scroll.tsv`.
    In `MOV073` the title already rises over the fading picture in frames 234-247, before the scroll starts at 248: hide those rows too.
  - The opening's logo card fades by un-mixing, not by filling (`docs/re/graphics.md` §Movies): the engine must match `movtext.shown()`.
  - `docs/polish.md` has open lines: wording Minors, fast subtitles, and three weapon names without their owner (if the weapon list can be
    made 8 px wider). After any text change `python -X utf8 tools/storypass.py` has the changed chapters read again by the review agent.
  - The caption of `MOV066` stands at row 192 because a subtitle is on the screen at the same time.
  - Subtitles need about 60 KB of the 70 KB left for the engine's payload; hook addresses: `docs/re/engine.md` §Hooks.
- **Disc 3:** translated in its own repo at the same time (D15). Shared text must stay equal: change it in both.
  To change there: `exe:012368`, Suzune's profile, has "priestess" for 神子; the glossary's word is "shrine maiden", as here.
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
