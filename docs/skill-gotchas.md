# Skill gotchas

One line each: the skill file it belongs in, then the fact.

- `references/setup.md`: PS1 `--selfcheck` at the default 900 frames failed on both discs (disc 1 was inside its opening movie, disc 2 not yet at the title); `--frames 1500` passes on both.
- `references/setup.md`: a sequel on the same engine can take the finished repo's `check.py`, `check_rom.py`, `doctor_check.py` and boot route; the route worked unchanged.
- `scripts/hooks/guard_bash.py`: a heredoc that only writes the words of the GitHub release command into a doc is blocked as if it were a release; write docs with the file tool.
