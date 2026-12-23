# Skill gotchas

One line each: the skill file it belongs in, then the fact.

- `references/setup.md`: PS1 `--selfcheck` at the default 900 frames failed on both discs (disc 1 was inside its opening movie, disc 2 not yet at the title); `--frames 1500` passes on both.
- `references/setup.md`: a sequel on the same engine can take the finished repo's `check.py`, `check_rom.py`, `doctor_check.py` and boot route; the route worked unchanged.
- `references/pipeline.md` §Recon: for a sequel on the same engine, match the two executables first (instruction words with addresses masked, runs of 12 that occur once): two thirds of the prequel's notes carried over in minutes (`tools/portmap.py`).
- `references/pipeline.md` §Recon: compare a sequel's strings with the prequel's before planning phase 6: 58 % of this script was already translated.
- `references/platform-ps1.md`: a script engine's handler table can carry flags (here 0x8000 = last argument is a string): comparing it with the parser's list of text opcodes proves none is missing.
- `scripts/ocr_jp.py`: it uses about 0.7 s a frame alone, but nine processes at once took 10-14 minutes each on 20 cores and starved the emulators into timeouts. Run 3 at most, and none beside `emu.py`.
- `references/graphics.md`: `ffmpeg fps=1/2,scale,tile` straight from the STR makes sheets of 41 movies in 7 s (`tools/moviesheets.py`).
- `scripts/hooks/guard_bash.py`: a heredoc that only writes the words of the GitHub release command into a doc is blocked as if it were a release; write docs with the file tool.
- `references/platform-ps1.md` (warps): a PS1 EXE loads front to back over several frames. A warp that waits only for its first patched word patches a tail that is overwritten later; wait for a word near the end of the EXE as well.
- `scripts/scene_states.py`: `--resume` compares states with the ROM's date only, so after an edit of the warp or scene script it keeps stale states. Run without it for the proof.
- `scripts/scene_states.py`: "blank final frame" on a movie scene can mean that the movie ended before the shot; shorten the hold.
- `references/emulator-qa.md` §Debug tool: a viewer that proves its shots by the window frame's colour rejects screens with frameless windows; look at the rejected shots before changing the test.
- `references/emulator-qa.md` §Debug tool: don't edit the warp or scene files while a regen runs. Every emulator reads them at its own start, so one run mixes two versions.
- `references/pipeline.md` §Extract: a string can stand right behind a jump table with no zero between, so a scan from zero to zero reads table bytes and text as one broken string and drops it (4 here, missed by the phase-1 scan and the string viewer). Give the extractor exact table ends, scan the whole file for kana runs apart from it, and test that every string start has a reference: a table end 4 bytes too far turned コンバート into バート without any gap.
- `references/pipeline.md` §Extract: for a sequel on the same engine, porting the extractor meant new addresses only; `script/` in the prequel's format lets phase 6 match rows by the Japanese column.
- `references/pipeline.md` §Identity build: right after the identity test, build a disc with every file moved (pad the EXE file and the first archive) and run the phase-2 scene list on it: 234 scenes and a pixel compare with the original's proof shots settled "may files grow and move?" in under 10 minutes.
