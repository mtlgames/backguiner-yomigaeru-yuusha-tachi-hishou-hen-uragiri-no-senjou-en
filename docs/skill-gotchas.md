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
