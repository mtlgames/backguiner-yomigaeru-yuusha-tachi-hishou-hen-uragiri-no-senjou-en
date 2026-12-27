# BackGuiner: Yomigaeru Yuusha-tachi - Hishou-hen "Uragiri no Senjou" (PS1, 2 discs) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: `~/.claude/plugins/marketplaces/retro-translation/skills/translate-retro-game/SKILL.md`; the skill directory is what `python tools/skill.py` prints). Read it before ROM, text or QA work. One-time after clone: `git config core.hooksPath tools/hooks`.

## Commands (run from repo root)
- Build:    `python -X utf8 build.py`        -> build/backguiner2_en_disc1.cue, build/backguiner2_en_disc2.cue (checks the dumps against `rom.sha1` first; puts the `en` column of `script/` on the discs; `--marker`: every line shows its id; `--qa ID=TEXT`: one draft)
- Fit:      `python -X utf8 tools/fit.py [ID ["draft"]]` (width gate: every English line against its window in `docs/boxes.tsv`)
- Check:    `python -X utf8 tools/check.py`  (disc hashes + tests + lint; the pre-commit hook runs this)
- QA gate:  `python -X utf8 tools/phase8.py` (tour newer than the build, verdict for every sheet, coverage, centring, phase 6, smoke; how to redo the tour: `docs/re/debug.md` §QA tour)
- Smoke:    `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/backguiner2_en_disc1.cue --out work/qa/smoke1 --route tools/routes/boot.txt --smoke` (and disc 2; originals: `python -X utf8 tools/doctor_check.py`)
- Warp:     `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/backguiner2_en_disc1.cue --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='<name>'" --var SCENE_FLAG=0x8000C010 --var SCENE_VAL=1 --frames 7000` (stops at the scene, `final.png`; scenes and their disc: `tools/debug/scenes_disc1.tsv`, `scenes_disc2.tsv`; `docs/re/debug.md`; never ask the user to play to a scene)
- Viewer:   `python -X utf8 tools/debug/view.py 034:02 exe:014` (any string by id prefix in the game's own box; `--build en|marker`)
- Movies:   `python -X utf8 tools/debug/movtour.py [MOVnnn ...]` (default: all 32 with text, a few minutes, run it in the background: shots and pace in `work/qa/movies/`; single frames without the emulator: `tools/debug/movshow.py OUT.png MOV036:280`)
- Debug tool check: `python -X utf8 tools/debug/regen.py` (all scenes, saves and strings, 6-30 minutes: run it in the background and leave `tools/debug/` alone meanwhile)
- Release:  `python -X utf8 tools/release.py --version X.Y` (patch + verify, phase 9; never publish without the user)
- Clean:    `python -X utf8 "$(python tools/skill.py)/scripts/clean.py"` (published projects: lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original discs: `rom/BackGuiner - ... (Japan) (Disc 1|2).bin/.cue`, one MODE2/2352 track each (gitignored; SHA-1s in `rom.sha1`, checked by `tools/check_rom.py`). Emulator: this repo's own PCSX-Redux QA fork in `tools/pcsx/` (release `qa-2`, URL in its `SOURCE.txt`; gitignored), BIOS `tools/bios/scph5500.bin`; disc tools `tools/mkpsxiso/` (v2.30), `tools/armips/` (v0.11.0), `tools/xdelta3/` (v3.1.0); restore any with the skill's `fetch_emu.py --version`. Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/` (TSV; format and codes: `docs/script-format.md`; `python -X utf8 tools/extract.py` refreshes it and keeps the English). Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.
- Prequel: the Kakusei-hen repo, `../backguiner-yomigaeru-yuusha-tachi-kakusei-hen-guiner-tensei-en/` on the owner's machine (read only, never edit it from here). Its `docs/re/`, `tools/` and `glossary.md` are the first place to look; prove each finding on these discs before relying on it.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose: their short tool list cuts each agent's start-up context from ~43k to ~9k tokens.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Boot: disc 1 plays an opening movie after the VING logo (start skips it), disc 2 goes straight to the title. Start opens the title menu, whose cursor starts on データロード (load), not ゲームスタート (new game).
- Run slow jobs that don't depend on each other (disc 1 and disc 2, tests, tours) side by side.
- Never pipe `emu.py` through tail/head: redirect to a file and read its exit code.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
