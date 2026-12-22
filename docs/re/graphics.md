# Graphics and the graphics-text survey

`tools/gfx.py render ARCHIVE OUT` draws every image; `sheet` makes a contact sheet. `tools/movies.py` cuts the movies from the
discs, `tools/moviesheets.py` makes a contact sheet of each.

Formats: TIM, `SPR`, `BG0`, `QMP` as in the prequel - verified (every image of every archive renders). Not decoded: `EFF1`
entries 48, 55, 57-60 (guess: effect scripts).

## Survey: every Japanese element drawn as graphics
Method (2026-12-23): all images of all archives rendered and looked at; `WALL0`, `WALL3`, `WALL5`, `ADV`, `BG` and small sprites
also read by local OCR. All 41 movies looked at every 2 s; OCR on the seconds between (not `MOV073`, all credits); `BTL.STR`
every 2 s. Not seen by this: movie text on screen for under a second, lettering too small for a thumbnail, map tiles (drawn
with one palette each). The marker tour of phase 5 is the second pass.

| # | Text | Where | Notes |
|---|---|---|---|
| G1-G9 | chapter cards 第1話 to 第9話 | `WALL2` 0-8 | the prequel's; same titles as there, so its redraws can be reused |
| G10-G18 | 第10話 壊滅! 空自基地; 第11話 激闘! 民間空港; 第12話 瀬川の影; 第13話 ミズハ出現; 第14話 古都は燃えて; 第15話 爆発 コンビナート; 第16話 突入 リゴルズ基地; 第17話 地下洞窟の戦い; 第18話 裏切りの戦場 | `WALL2` 9-17 | chapter cards, 320x240 TIM; card 10 seen in the game (`work/qa/new2_1`) |
| G19 | タイトル未定 ("title undecided") | `WALL2` 18-26 | placeholders; guess: never shown |
| G20 | 作戦準備 | `WALL2` 27, 28 | "mission preparation", left and right |
| G21 | バックガイナー logo + よみがえる勇者たち | `WALL1` 89 | title |
| G22 | same + 覚醒編「ガイナー転生」 | `WALL1` 94 | the prequel's title (guess: used with disc 3) |
| G23 | same + 飛翔編「うらぎりの戦場」 | `WALL1` 95 | title |
| G24 | ビング株式会社 under VING | `WALL3` 0 | publisher card |
| G25 | 機体改造, 機体, 搭乗者, 強化項目 | `WALL3` 59 | upgrade screen: heading and three labels |
| G26 | title logo, as G23 | `MOV036` ~16-24 s | opening; fades in and out |
| G27 | staff cards (list below) | `MOV036` ~24-138 s | fade in and out over moving pictures |
| G28 | 3日後 | `MOV064` 0-3 s | caption |
| G29 | 静岡県沖 | `MOV066` ~28-33 s | caption, bottom centre |
| G30 | full credits | `MOV073` ~16-206 s | scrolling, on black |
| G31 | 製作 over VING | `MOV073` ~240-258 s | end of the credits |
| G32 | 次回予告 | `MOV075` ~4 s | white on black |
| G33 | 完結編「そして、明日へ」 | `MOV075` ~114-120 s | title of the third part, never released |
| G34 | つづく | `MOV075` ~134 s | under the English BACK GUINER logo |
| G35 | 特機 / 特警 on robots | `WALL3` 26 and others, `BTL.STR`, `MOV037` ~23 s, `MOV058` ~82 s and others | markings inside the animation art |
| G36 | small print of an ID card | `MOV045` ~80-85 s | not readable in the original either |

G35 and G36 stay Japanese (D12): markings and props inside the art, as the prequel's D16. Everything else is redrawn. The
prequel's `WALL1` 89 and 94 and `WALL3` 0 have the same text as G21, G22 and G24, and its redraws are in `graphics/en/` there.

Staff cards of `MOV036`, in order (read at full size): エグゼクティブプロデューサー 菅原良蔵; キャラクターデザイン・メカニック原案 平井久司;
メカニックデザイン 大塚健 (スタジオへらくれす) (small, check again in phase 6); 美術監督 地蔵本拓嗣 (地蔵スタジオ);
色彩設定・撮影監督 増田雄一; 音響監督 田中英行 (AUDIO・タナカ); 音楽 古川崇, 野平賢一, 竹本純, 森川悟, 国井稔; 制作協力 岸田隆夫
(ビングキッズ); ゲームディレクター 平澤健一; 監督 能戸隆; 製作 ビング.

Already English: WEAPON, UNIT, PILOT, Normal, TARGET, OK, Player Turn, Enemy Turn, STAGE CLEAR, GAME OVER, BACK GUINER.
PUSH START BUTTON is a string in full-width letters, not a picture.

## Movies
STR, 320x240 (`BTL` 192x144), 15 fps, with XA sound. The numbers go on from the prequel's: `MOV033` and `034` are on its discs too.
`MOV036` is the opening, `037` a recap of the prequel, `073` the ending, `075` the preview of part three. No movie has
subtitles; all voices need them (phase 6). `DATA/AMOV.BIN` holds the length in frames of movies 1-75, u16 each (0: none).
