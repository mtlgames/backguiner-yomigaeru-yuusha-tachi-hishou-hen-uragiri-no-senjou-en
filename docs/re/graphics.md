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

| # | Text | Where | Notes | English |
|---|---|---|---|---|
| G1-G9 | chapter cards 第1話 to 第9話 | `WALL2` 0-8 | the prequel's; same titles as there, so its redraws can be reused | drawn: `graphics/en/WALL2_0` to `8.png` |
| G10-G18 | 第10話 壊滅! 空自基地; 第11話 激闘! 民間空港; 第12話 瀬川の影; 第13話 ミズハ出現; 第14話 古都は燃えて; 第15話 爆発 コンビナート; 第16話 突入 リゴルズ基地; 第17話 地下洞窟の戦い; 第18話 裏切りの戦場 | `WALL2` 9-17 | chapter cards, 320x240 TIM; card 10 seen in the game (`work/qa/new2_1`) | drawn: `graphics/en/WALL2_9` to `17.png` |
| G19 | タイトル未定 ("title undecided") | `WALL2` 18-26 | placeholders; guess: never shown | drawn: `graphics/en/WALL2_18` to `26.png` |
| G20 | 作戦準備 | `WALL2` 27, 28 | "mission preparation", left and right | drawn: `graphics/en/WALL2_27`, `28.png` |
| G21 | バックガイナー logo + よみがえる勇者たち | `WALL1` 89 | title | drawn: `graphics/en/WALL1_89.png` |
| G22 | same + 覚醒編「ガイナー転生」 | `WALL1` 94 | the prequel's title (guess: used with disc 3) | drawn: `graphics/en/WALL1_94.png` |
| G23 | same + 飛翔編「うらぎりの戦場」 | `WALL1` 95 | title | drawn: `graphics/en/WALL1_95.png` |
| G24 | ビング株式会社 under VING | `WALL3` 0 | publisher card | composed: `tools/redraw.py`, over the disc's picture |
| G25 | 機体改造, 機体, 搭乗者, 強化項目 | `WALL3` 59 | upgrade screen: heading and three labels | composed: `tools/redraw.py`, over the disc's picture |
| G26 | title logo, as G23 | `MOV036` ~16-24 s | opening; fades in and out | drawn: card `MOV036:c0` |
| G27 | staff cards (list below) | `MOV036` ~24-138 s | fade in and out over moving pictures | drawn: cards `MOV036:c1` to `c11` |
| G28 | 3日後 | `MOV064` 0-3 s | caption | drawn: card `MOV064:c1` |
| G29 | 静岡県沖 | `MOV066` ~28-33 s | caption, bottom centre | drawn: card `MOV066:c1`, above the subtitles |
| G30 | full credits | `MOV073` ~16-206 s | scrolling, on black | composed: `movies/credits.tsv`, in the game's font by the engine |
| G31 | 製作 over VING | `MOV073` ~240-258 s | end of the credits | drawn: card `MOV073:c1` |
| G32 | 次回予告 | `MOV075` ~4 s | white on black | drawn: card `MOV075:c1` |
| G33 | 完結編「そして、明日へ」 | `MOV075` ~114-120 s | title of the third part, never released | drawn: card `MOV075:c2` |
| G34 | つづく | `MOV075` ~134 s | under the English BACK GUINER logo | drawn: card `MOV075:c3` |
| G35 | 特機 / 特警 on robots | `WALL3` 26 and others, `BTL.STR`, `MOV037` ~23 s, `MOV058` ~82 s and others | markings inside the animation art | kept: D12 |
| G36 | small print of an ID card | `MOV045` ~80-85 s | not readable in the original either | kept: D12 |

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
subtitles; ours are in `movies/subs.tsv`. `DATA/AMOV.BIN` holds the length in frames of movies 1-75, u16 each (0: none).

English for the movies, all drawn at run time by the engine (phase 7), nothing re-encoded:
- `movies/subs.tsv`: subtitles, start and end in seconds. No words at all: `MOV043`, `046`, `055`-`057`, `065`, `072` (cries, music,
  silence); only a song: `036`, `073` (D16). `BTL.STR` (6.5 minutes of battle animations) was only transcribed by machine: one shouted
  attack name at most, and the battle quotes are printed as text, so it has no subtitles, as in the prequel.
- `movies/cards.tsv` (G26-G29, G31-G34): frames, boxes and layout; `tools/movtext.py` draws them to `graphics/en/movies/` and
  explains the columns. How to take the Japanese away: below.
- `movies/credits.tsv` (G30): 160 lines at their row in the strip; `tools/credits.py` measures the scroll (`movies/scroll.tsv`) and
  joins the strip. `MOV073`: scrolls from frame 248 to 3347; the title already rises over the fading picture in frames 234-247.

Cards on a picture: the strokes (`_jp.png`) are filled, each column straight between the pixels above and below them (the decoder's strips are 16 pixels wide but full height), and the English is
blended on. The staff cards have no test for Japanese left (white can also be the drawing): look at `work/gfx/movie_cards.png`.

The opening's logo (`MOV036:c0`, frames 221-339; the same as in disc 3's repo) needs more:
- Its strokes are the outline of `WALL1` 95, which stands on the same pixels, grown by two; its English has an alpha channel.
- Its fades are straight lines of 30 and 36 frames (`movtext.py --measure` prints measured/used strength). The logo is too large to
  fill while the English is faint: the robot and the ship behind it would be torn into streaks. There it is taken out of the mixture:
  `(frame - k * logo) / (1 - k)` on the pixels of `WALL1` 95, k = strength. `logo` is the logo **as the movie shows it**, the mean of the
  frames at full strength (`movtext.look()`, 11,665 pixels): `WALL1` 95 itself has other levels and leaves coloured outlines.
- From k = 0.5 on (`LOGO`) it is filled, and the English is solid by then: it comes in between k = 0.12 and 0.5. A console has no time to
  un-mix, fill and blend in the same frame (D20).
- `tools/phase6.py` fails on orange of the Japanese outside strokes and English, and on any frame of the fades with a torn picture or
  Japanese left.

The engine must do the same as `movtext.shown()`, with `behind()` for the picture under the English. `look()` is made from the
player's disc when the build runs, never committed.
