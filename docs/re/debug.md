# Debug tool, game flow and addresses

Everything is in `tools/debug/`. It works on the original discs and on a build (`--build en|marker`), patches RAM only, and needs
no save of a player. `python -X utf8 tools/debug/regen.py` proves all of it (6-30 minutes; `--only scenes|view`; `--resume` keeps old states even after an edit of the scenes).

| File | What |
|---|---|
| `warp.lua` | `emu.py --script`: cold boot to a scene by name (`--var "SCENE='upgrade_0b'"`); logs drawn strings (`S`), their boxes (`BOXES=1`) |
| `scenes.lua` | the scenes: stage, the script to run, keys, and the test that the scene is really there |
| `scenes_disc1.tsv`, `scenes_disc2.tsv` | the scene lists that `scene_states.py regen` plays; `scenes_saves.tsv`: one scene for save-only runs |
| `view.py`, `view.lua` | string viewer: any string id in the game's own windows, `view.py 034:02 exe:014` |
| `save.py` | edits a memory card save (stage, turn, variables, units, `cleared`) and mends both checksums; `--prequel` for its saves |
| `regen.py` | the phase-2 check: scenes of both discs, edited saves, viewer. `--build marker` or `en`: on the discs of `build.py`, with saves those discs write |
| `build.py --marker` | discs whose every string is its own id with filler (`tools/marker.py`): `54:02fe`, `x13640` (EXE), `u12` `p12` `w12` (names), `s03` (speakers). `--qa ID=TEXT` puts a draft on a disc |
| `boxlog.py`, `idcheck.py` | read a marker run: every window a group of strings is drawn in, Japanese still drawn; every string's id found in its shot |
| `stress.py` | saves with extreme values (widest pilot, unit and weapon names, full and lowest numbers, a full card, a full card of the prequel) and their menus, both builds |
| `qasheets.py` | review sheets, English beside the original, from the shots of the tour |
| `cover.py` | which translated strings no scene or viewer page drew; `docs/text_unshown.tsv` waives with a reason |
| `cheat.lua` | agent playtests (`docs/playtester-brief.md`): the player's units don't lose HP, enemies have 1 HP |
| `tools/phase8.py` | the phase-8 check: all shots newer than the build, verdicts, coverage, centring, story, smoke |

### QA tour
After any change to the build, in this order. Emulators take 270 MB each and stand still beside programs that use every core: at most 8 of ours.
1. `python -X utf8 build.py`, then `tools/check.py`; `tools/storypass.py` if `tools/phase6.py` names changed chapters.
2. Side by side: `tools/debug/regen.py --build en --only scenes`; `tools/debug/view.py --build en --out work/qa/view_en`;
   `tools/debug/movtour.py`; the publisher card of each disc, `emu.py build/backguiner2_en_disc1.cue --out work/qa/boot/en1 --frames 850
   --shots 840` (disc 2 to `en2`). Then `tools/debug/stress.py --build en`: it uses the save the scenes write.
   The original's side (`view.py`, `movtour.py --rom`, `regen.py --only scenes`, `stress.py --build jp`, boots to `jp1`, `jp2`) is needed once.
3. `tools/debug/qasheets.py text`, `scenes`, `movies`, `stress`: four processes side by side.
4. `qa_gate.py init work/qa/manifest.tsv work/qa/tour --glob "*.png" --build build/backguiner2_en.sha1`, `todo --out-dir work/qa/chunks`,
   `vqa.py` with `docs/visual-qa-brief.md`. Sheets with the same pixels keep their verdict,
   if `qa_gate.py check` ran between the two tours (it stores the pixels that passed): `phase8.py` does.
5. `tools/phase8.py`.

## Scenes
- `stageN` chapter card, `talkN` first battle dialogue, `battleN` the map (10-13 on disc 1, 14-18 on disc 2).
- Menus: `title menu newgame newgame2 newgame3 load options events events2-8 songs songs2-3 chars chars2-3 import digest_disc options_disc`.
- Battle, all on stage 10 with Kinglead at 1F,45 beside two enemies: `unit_menu status forecast attack exp level_up destroy repair
  synchro burning gainer gainer_change chant enemy_turn turn_over` and more; the system menu: `system config_* save unit_list map`.
- Rare in play: `wait` (a unit that has not acted), `pop_ammo pop_hp pop_synchro pop_burning pop_item` (over a unit), `float_bombs`,
  `saved_unit` (Full Repair), `room_config` (the settings in adventure mode, cross button), `goal7_child`.
- Around the battle: `goal10-18 save_clear saved_clear saved_list record retry record_end`, `equip* weapon_cost`, `upgrade_0b`-`15` (one
  per unit), `prepare prepare2`.
- Story: `s34_* s35_* s36_*` (this game's three story scripts, by entry point), `adv11-16`, `room1-9`, `mov33-75`, `char01-26`.
- Not there: introductions 4, 13, 14, 16 and 17 (empty, people of the third game) and the prequel's story and movies, which the event
  list plays from disc 3 only. The viewer shows the prequel's text that is still in the scripts.

## What the warp patches (RAM)
**Wait until the whole EXE is there:** it loads front to back over several frames, so the first patched word can be right while the
tail is still missing. The warp waits for the word at 8006CB60 (09070501) as well.

| Address | What |
|---|---|
| 80033028, 800330B0 | title: start pressed (`jal 800280F8`) |
| 80032D1C, 80032DB8 | title menu: cursor, confirm |
| 80032A60 | new-game menu: choice |
| 80032690, 8001621C | recap movie, opening movie: skipped |
| 8003265C, 80023BD0 | disc check |
| 80032634 | first stage (`addiu a1,zero,10`) |
| 8001B264 | the call that plays the chapter's story (`jal 80028D98`): goes to the scene's own script |
| 80033A90 | lists: every event, song and character counts as seen |

## Addresses (read in the listing, used by the tool)
| Prequel | Here | What |
|---|---|---|
| 80015098 | 80015E7C | main |
| 80032464 | 80032CE4 | title menu; load 80032AFC, options 80032B44, list screen 80033A4C |
| (none) | 800329C8 | new-game menu (its list 800328A4); start of this game 80032468(1), with import 80032468(0), digest 80032350 |
| 8001AAF8 | 8001BF38 | new stage: runs `TALK` 111 |
| 8003454C | 800350CC, 800350EC | stage loop |
| 80035780 | 8003641C | turn loop |
| 800335F0 | 80033ECC | game over |
| 80033CE4 | 800345F8 | "record?" prompt and save screen, argument 0, 1 or 2 |
| 80023D94 | 80023B30 | disc check; the "change the disc" prompt is 800239BC |
| 8003055C | 80030A14 | movie player |
| 80034954 | 80035550 | after the last stage |
| 8003F540 | 80041124 | may this unit do ガイナーチェンジ: pilots 1-4, synchro 1200 or more, stage 9 or later |
| (none) | 80042AA4 | attack with its cut-in; 80042C20-80042D20 draws the chant (weapon flag 0x20; texts in table 80069570) |
| 8002DB74 | 8002DBB0-8002E050 | save: build and checksums |
| 80028E70, 80028EEC, 80028A60 | 80028D1C, 80028D98, 80028A54 | scripts: run entry (other script), run entry, interpreter |
| 80025E84, 80026778, 800267D0, 80027804 | 80025CB8, 80026448, 800264F8, 800278B0 | text: print, printf, message, menu |
| (none) | 80027A10, 80027C20 | menus whose lines can be off: script op 5F, op 60 (upgrades; its window is opened by 110:028E) |
| 8002596C | 80025884 | putchar |
| (none) | 8002BA3C | returns here after drawing the speaker's name |
| 8002C11C, 8002C154 | 8002C638, 8002C670 | get, set variable |
| 8002BD80, 8002BDD4, 8002BE2C | 8002C280, 8002C2D4, 8002C32C | set, clear, get flag |
| 8007B0B8, 8007ADD0 | 8007D968, 8007D7C0 | variables (s16: 83 turn, 85 stage, 87 P modules), flags |
| 8006A630, 8006A51C, 8006A274 | 8006CE08, 8006CCF4, 8006C9D4 | script buffers, loaded numbers, context pointer |
| 8007F042, 8007F650 | 80081902, 80081F38 | script running, copy of the save header |
| 800938B0 | 800961D8 | unit pointers + side * C0 (counts 80081F56 / 57); in a unit +22 HP, +24 synchro, +26 burning, +28 EXP |

More data: current window 8006C8D8; disc in the drive 80081909; back-to-title flag 8006CAB5; part of the series 80081FA4 (0 覚醒編,
1 飛翔編); finished flags 80081FA5. Last stage of each part 8006C918 (09 12 1B), last one on its first disc 8006C920 (05 0D 16).
Tables of the options menu: events 800687F4 (stage u8, disc u8, string at +4), songs 80068A64, characters 80068B34.

## Flow
- Title menu: ゲームスタート, データロード (cursor starts here), オプション. New game opens a second menu, confirmed with **circle** (start does
  nothing there): 飛翔編から始める; 覚醒編の続きから; 覚醒編ダイジェスト版 (disc 3).
- A new game plays `MOV037` (recap) and more movies, then the story and battle of **stage 10**: stages 10-18 are this game.
  Start skips movies and scenes, circle advances text.
- `TALK` 111 is the chapter flow: entries 64 before the battle, 6E after it, C8 and D2 stage set-up. 67 and 68 ask "prepare for the next
  mission?", 110 is the upgrade screen (entries 0B-15 = unit), 61-66 are the walking parts of stages 11-16 with the rooms 101-109,
  34-36 the story, 46 the character introductions.
- The unit menu opens by itself again after ガイナーチェンジ.
- Options: event replay (77 titles, those of stages 1-9 need disc 3), 25 music tracks, 26 character introductions.

## Saves
`BISLPS-01446BG` + slot, the prequel's `BISLPS-01217BG` + slot; same layout. Checksums: 27E over 200-27D and 1580 over 200-157F.
A save with turn 1000 goes on with the story after that stage. Stage 13 cleared loads on disc 1 only (disc 2 asks for disc 1) and goes
to "record the game so far?" before the change of discs.
A save with turn -1 ("Opening" in the list) starts its chapter at the first scene: what the playtests start from, `save.py edit
work/saves_en/base_clear.mcd OUT.mcd stage=N turn=-1` (11-13 on disc 1, 14-18 on disc 2; 17 and 18 start at the mission preparation).
The importer (list at 80012A2C) takes a prequel save only if bit 3 of header byte 26D ("finished") is set; `save.py ... cleared=1` sets it.
