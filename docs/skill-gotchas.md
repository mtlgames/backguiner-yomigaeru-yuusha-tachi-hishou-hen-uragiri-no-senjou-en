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
- `references/pipeline.md` §Marker: porting a finished engine to the sequel: the only two mistakes in 760 lines of patches were a script offset copied from the prequel and swapped saved registers in one function. Let the build fail on an offset with no instruction, and compare register use, not only addresses.
- `references/pipeline.md` §Marker: a viewer that shows every string is not enough for the width gate: here 5 strings had only been seen in the viewer's window, and 2 of them have a window of their own in the game (88 and 180 px). List the groups whose only shots are the viewer's, find who calls them, add a scene for each.
- `references/pipeline.md` §Width gate: a catch-all group (here "free": any window a script opens itself) hides five sizes behind one width. Group by the window's size.
- `references/platform-ps1.md`: free RAM next to a buffer can be checked without a trap fill if a savestate of every scene of the original exists: read the range out of all of them (240 states in a few seconds; a `.sstate` is gzip, the RAM is found by a piece of the EXE).
- `references/pipeline.md` §Marker: an emulated-CPU test of a text engine needs a stub for the BIOS call that finds a 16-pixel character (B(51h)); without it a 2-byte character raises a CPU exception that looks like an engine bug.
- `references/translation.md` §Voiced FMV: whisper fills silence and music with stock phrases ("ご視聴ありがとうございました", "次回予告"). Two whole-file passes (plain; voice detection plus a names prompt) and then 10-20 s clips of what differs settled nearly every line; a third whole-file pass added nothing.
- `references/emulator-qa.md`: a window drawn later wipes the end of a label before it with its leading blanks, and the width gate can't see it: look at every fixed label next to a number.
- `scripts/hooks/guard_bash.py`: it lets `python -` with no input through, which opens an endless prompt; worth blocking.
- `scripts/qa_gate.py` (verdict): "None. <a comment>" under Critical or Important counts as a finding and turns an ok into an issue; ask the reviewer for a bare "None", or let the script accept a line that starts with "None.".
- `references/platform-ps1.md`: the CPU's scratchpad (1F800000, 1 KB) is often untouched by a game (search the listing for `lui 0x1F80`): tables that a drawing loop reads for every pixel belong there.
- `references/platform-ps1.md`: Unicorn runs MIPS without load delays or the pause after `mflo`, so tests on it pass code that fails on a console: check the assembled words for both (`tests/test_hazards.py`).
- `references/platform-ps1.md`: Unicorn's Python binding raised CPU exceptions on MIPS with a memory-read hook, and crashed in threads and worker processes while that hook was on; count costs in the block hook and use processes.
- `references/pipeline.md` §Checks: hold drawn pictures against the wanted ones with a limit measured on correct output. Small sheets looked fine while a colour table overwrote itself and put dark specks round every letter.
- `scripts/qa_gate.py`: verdicts carry over to an equal sheet only if `check` ran after they were written and before the next `init`; after `init` straight after a re-tour every changed file time cost 455 sheets a second review. `init` could store them itself.
- `references/pipeline.md` §Checks: a question and its choices are two strings in one window. Count their lines together: each fitted alone, and three choices scrolled the question away.
- `references/graphics.md`: removing fading white letters from a movie by filling from the neighbours tears the picture while the letters are faint. Bound the fill by what white of that strength can have changed: `(p - 255k)/(1 - k) <= new <= p`, some levels to spare.
- `references/platform-ps1.md`: `armips` keeps `@@label` inside a `.macro` apart for each use, so a branching macro can be used three times in a row.
