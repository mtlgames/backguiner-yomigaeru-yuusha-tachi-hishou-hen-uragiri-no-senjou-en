# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. v1.0 built, verified and published 2026-12-24 (GitHub release `v1.0`; built with `python -X utf8 tools/release.py --version 1.0 --force`).
- **Done:** phase 0 (setup). Phase 1: same engine as the prequel; archives, compression, scripts, text codes, fonts, name
  tables and EXE strings are documented in `docs/re/` and tested on these discs. Phase 2: `tools/debug/` reaches every stage,
  menu, battle screen, story scene and movie of both discs from a cold boot, shows any string in the game's own windows and edits
  saves (`docs/re/debug.md`). Its check, `tools/debug/regen.py`: 246 scenes, 9 edited saves, 5,532 strings, 6-30 minutes.
  Phase 3: all archives, compressed blocks and both discs repack byte for byte, and files may grow and move.
  Phase 4: all text is in `script/` (`docs/script-format.md`). Phase 5: the prequel's English engine runs here (`docs/re/engine.md`).
  Phase 6: 3,590 of the 3,648 rows are English and on the discs `build.py` makes; the 58 others are debug menus and pure numbers.
  Phase 7: pictures, subtitles, movie cards and credits are on the discs (`docs/re/engine.md` §Movies, §Pictures), `docs/polish.md` is
  settled. Tests compare the built discs with the originals: only what should differ does. Played on the English discs: every scene,
  save and string (`regen.py --build en`), all 32 movies with text (`movtour.py`), both boots.
  Phase 8: 694 sheets, English beside the original, each judged by an independent review agent: every string, scene, movie and
  12 stress saves (longest names, extreme numbers). Every finding is fixed or ruled in `docs/polish.md`, and in D20 and D22. Worst
  one fixed: the menus "weapons / upgrade / nothing" of scripts 061-068 scrolled their question away; `tools/fit.py` now counts lines.
  Phase 9: agent playtesters played all nine chapters, the ending and the menus, one save per chapter (`docs/playtester-brief.md`,
  `work/playtest/`). Every report line is fixed or ruled in `docs/bugs.md`; the worst: chapter 16 could not be won and showing a pilot's disc
  to the guard in chapter 11 crashed, both from jumps that kept their old target (`tak.targets()`). `tools/release.py` builds, gates and
  packs `release/BackGuiner_Soaring_EN_v1.0.zip`.
- **Next:** the player reports in GitHub issues. The owner's human QA session of 2026-12-24 filed no reports.
  - After any change to the build the tour is out of date: redo it as in `docs/re/debug.md` §QA tour (about 15 minutes, sheets with the
    same pixels keep their verdict), so collect fixes before building. After a text change also `python -X utf8 tools/storypass.py`.
  - About 2 KB are left for more text in the executable; how to get more: `docs/re/engine.md` §Memory.
- **Known limit:** in the opening, every other frame of the logo's two fades (about 1 s each) is left out in the emulator (D20). Not tried on a
  real console, like everything here. While a staff card of the opening fades, faint marks round the removed Japanese can show for a
  fraction of a second, and fine lines behind a card can be missing while it stands (D22).
- **Disc 3:** translated in its own repo at the same time (D15). Shared text must stay equal: change it in both. To change there:
  - `exe:012368`, Suzune's profile, has "priestess" for 神子; the glossary's word is "shrine maiden", as here.
  - From phase 8, all in shared text or code: a question with three choices needs its choices beside it (`067:02b7`, `068:02b5`, the
    Maintenance Chief in 061-066), "Which machine do you want[n]to upgrade?", `exe:01312C` PUSH START, `exe:0102C0` disc prompt,
    `exe:0103A4`, centred pop-ups and menus in `script/exe.tsv`, `061:335d` posters, `110:0307`, `110:0344`, `014:0c34`, `016:133d`, `035:0c02`,
    `035:0e38`, `036:1724`, `063:170f`; the three name plates of `TALK` 46 (`insert.TRIOS`); the weapon columns, the "Wait without acting?" window
    and the bounded fill of the staff cards (`engine.asm`, `movies.asm`, `movtext.py`).
  - **A crash and a dead end, from the playtest:** its `tools/tak.py` has the same wrong list of branch targets this repo had. `targets()` must
    return the last argument for ops 09-0C (`docs/re/scripts.md`, commit dc5098c); disc 3 has both scripts it breaks (`016:0d43`, `061:32b7`),
    and its v1.0 zip was built with it. Rebuild it. Not changed from here.
  - Also from the playtest, as far as disc 3 shows them: `exe:0145F0`, `exe:0145C8`, `exe:0148E8`, `exe:014978`, `exe:013160`, `exe:0145A0`, the
    centred chants `exe:0146F4` to `exe:014850`, `015:0aee`, `035:281d`, `035:3758`, `036:1049`, `066:0a6b`, the F of the title font (`redraw.py`).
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
  - Publish `release/BackGuiner_Soaring_EN_v1.0.zip`? And rebuild disc 3's patch with the fix above before it goes out (or as v1.1)?
  - The emulator window's keyboard input was not tried by hand; scripted input works. To test: run `tools/pcsx/pcsx-redux.exe`,
    open a disc and press start.
