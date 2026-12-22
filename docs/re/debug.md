# Game flow and the addresses a debug tool needs

Start for phase 2: the prequel's warp (`tools/debug/` there, explained in its `docs/re/debug.md`) patches these places.
Addresses found with `tools/portmap.py`: "code" = the same instructions, "refs" = what the same instructions point at. **Read the
listing (`tools/exedis.py ADDR`) before patching:** the code around the title menu and the stage loop has changed.

| Prequel | Here | What |
|---|---|---|
| 80015098 | 80015E7C | main |
| 80032464 | 80032CE4 | title menu |
| (none) | near 80032880 | new-game menu: 飛翔編 / 覚醒編の続き / ダイジェスト (uses string 80013048) |
| 8001AAF8 | 8001BF38 | new stage: runs `TALK` 111 |
| 8001ABB0 | 8001B264 | the call that plays the chapter's story (`jal 80028D98`) |
| 8003454C | 800350CC | stage loop |
| 80035780 | 8003641C | turn loop |
| 800335F0 | 80033ECC | game over |
| 80033CE4 | 800345F8 | save screen |
| 80023D94 | 80023B30 | disc check |
| 8003055C | 80030A14 | movie player |
| 80034954 | 80035550 | after the last stage |
| 8003F540 | 80041124 | ｶﾞｲﾅｰﾁｪﾝｼﾞ |
| 8002DB74 | 8002E02C | save checksum |
| 80028E70, 80028EEC, 80028A60 | 80028D1C, 80028D98, 80028A54 | scripts: run entry (other script), run entry, interpreter |
| 80025E84, 80026778, 800267D0, 80027804 | 80025CB8, 80026448, 800264F8, 800274F4 or 800278B0 | text: print, printf, message, menu (check which) |
| 8002596C | 80025884 | putchar |
| 8002C11C, 8002C154 | 8002C638, 8002C670 | get, set variable |
| 8002BD80, 8002BDD4, 8002BE2C | 8002C280, 8002C2D4, 8002C32C | set, clear, get flag |
| 8007B0B8, 8007ADD0 | 8007D968, 8007D7C0 | variables (s16), flags |
| 8006A630, 8006A51C, 8006A274 | 8006CE08, 8006CCF4, 8006C9D4 | script buffers, loaded numbers, context pointer |
| 8007F042, 8007F650 | 80081902, 80081F38 | script running, copy of the save header |
| 800938B0 | 800961D8 | unit pointers |

Verified in the game: print and putchar (hooked, `tools/debug/charlog.lua`). The rest: matched code, not run yet.

## Flow
- Title menu: ゲームスタート, データロード (cursor starts here), オプション. New game opens a second menu, confirmed with **circle** (start does
  nothing there): 飛翔編から始める; 覚醒編の続きから (imports a cleared save of the prequel, `BISLPS-01217`); 覚醒編ダイジェスト版 (disc 3).
- A new game plays `MOV037` (recap) and more movies, then the story and battle of **stage 10**: stages 10-18 are this game.
  Start skips movies and scenes, circle advances text.
- Disc 2 asks for disc 1 when a new game is started (seen, `work/qa/new2_2`).
- `TALK` 111 (file index 110) is the chapter flow, as in the prequel: entries 64 before the battle, 6E after it, C8 and D2 stage set-up.
- Options: event replay (77 titles, those of stages 1-9 need disc 3), 25 music tracks, 26 character introductions.

State right after the first typed dialogue (disc 1, original): `work/states/first_dialogue.state`. Route to it: `boot.txt`,
then up, circle, 400 frames, circle, 250 frames, 8 x (start, 60 frames), circle to advance.
