# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon is next (phase 0, setup, passed 2026-12-23: `python -X utf8 tools/doctor_check.py`). No build yet.
- **Done:** phase 0. Both discs hashed in `rom.sha1`; emulator, BIOS and disc tools in `tools/` (versions in `AGENTS.md`);
  `tools/check.py` runs from the pre-commit hook; `tools/routes/boot.txt` takes both original discs from a cold boot to the
  title menu; `emu.py --selfcheck --frames 1500` passes on both.
- **Next:** phase 1. The prequel's repo (path in `AGENTS.md`) has finished phases 1-7. Start by comparing the two games:
  file lists, archive format, text encoding, script opcodes and the executables. Port its `docs/re/` notes and `tools/`
  (`disc.py`, `tak.py`, `bpe.py`, `exedis.py`, `extract.py`...) only where a test on these discs proves they hold.
  Nothing about this game's formats has been checked yet.
- **Known graphics text so far** (seen at boot, for the phase 1 survey): VING publisher card, title logo with
  よみがえる勇者たち and 飛翔編「うらぎりの戦場」, title menu, staff names over the opening movie.
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) the emulator window's keyboard input was not tried by hand, as nobody was at the
  machine; scripted input works. To test: run `tools/pcsx/pcsx-redux.exe`, open a disc and press start.
