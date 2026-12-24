# Visual-QA reviewer brief - BackGuiner, Hishou-hen

You review contact sheets from the English build of BackGuiner: Yomigaeru Yuusha-tachi - Hishou-hen (PlayStation, 1998) and give
each one a verdict. Read-only on everything except your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv`.
- `glossary.md`: the binding names.

## Judge
Every row of a sheet is one screen, twice: **the English build on the left, the original Japanese game on the right**.
Japanese on the right is expected and never an issue. The yellow line above a row names the string or scene.
Look at every row, and read the English letter by letter. An `issue` is any of these on the LEFT:
- Japanese still visible;
- text overflowing its window or column, clipped by a frame, touching the next column, or running off the screen;
- text off-centre where the original centres it;
- garbage, wrong or missing letters, a strike or stray pixels across letters, leftovers of an earlier text;
- a word split over two lines, or a page that ends in the middle of a sentence where the original's page does not;
- a window that is empty where the original has text (a row of dots in the original is dots in English too);
- a cursor or icon over a letter, two choices joined on one line, a name plate that doesn't fit its name;
- a number, name or label that is gone or at the wrong place compared with the original;
- English that is wrong: a typo, broken grammar, a meaning that contradicts the Japanese beside it, a name that differs
  from the glossary.

A defect that repeats across rows or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor" or
"nit" is never a reason for `ok`.

Not a bug, `ok`:
- Sheets `text/`: strings shown one after another by a debug viewer on a black background. Lines are split over windows
  and pages differently from the Japanese on purpose. `text/exe_*` and `text/sta*` show menu strings and names in a
  generic window, not in their real one, so `%d` and `%s` are printed as they are, and a window much too big, a missing
  second column, or a line that wraps there is no bug. Judge only their letters, spelling and meaning. The game prints `%%`
  as one `%`, so a column after it stands further off than here.
- Windows and name plates wider than the original's: widened for English.
- A "..." line whose window shows dots; text still typing out; a cursor mid-blink; a fade; an animation or a walking
  unit caught at another moment than the original's; a random damage number or hit that differs.
- Sheets `movies/*_subs`: strips from the bottom of movie frames. The English subtitle has no counterpart in the original,
  which has only speech. Thin white letters with a black outline are the style. Judge if they can be read, fit and are
  good English. The words of a song (`MOV036`, `MOV073`) have no subtitles on purpose.
- Sheets `movies/*_cards`: titles, staff cards and credits redrawn in English on cleared rows. A frame at the start or
  end of a card may be faded or black for a few frames. English lettering of the original stays as it is.
- Sheets `stress/`: made-up saves with the longest names and extreme numbers, so units, pilots and stats that make no
  sense together are meant. If the original's screen breaks in the same way (a bar past its end), it is the game's own.
  The two sides may show different screens when a press was lost: `issue`, "screens differ".
- Emblems painted on robots (特機, 特警) and the print of an ID card in `MOV045` stay Japanese.
- Bars of HP, SYNCHRO, BURNING and EXP pulse between dark and bright on both discs: another shade is no bug.
- Capital labels the original has in English (HP, UNIT, PILOT, WEAPON, Normal, TARGET, Player Turn...).
- Ruled and kept (`docs/polish.md`): `sta0:040` to `sta0:042` with given names only; "Police Officer" and "Ground Soldier"
  (`sta1:029`, `sta1:030`); "Armored Troopers" (`exe:01048C`); "Segawa & Minato's Room"; "Commanders" for "Enemy commanders";
  `exe:0136BC` "Awakening:" without "Chapter"; "Bio-Missile", "Beam Whip" and "Earth Slash" without their owners' names;
  memory-card titles without "Data"; credit names without an official reading (D18 in `docs/decisions.md`);
  "Kisarazu Base" without its owner (`006:22b3`); `058:0c39`; "Roger!" (`031:0f28`); "Trooper Pilot" (`sta1:031`); "Arm Missiles"
  (`sta2:057`), "Bad Bang Chop", "Bastride Cannon", "Elfungus Flame"; the comma that ends `107:036b` and `101:0400` (the room's name follows it in
  the game); "%d." (`exe:012B3C`); a cleared game in the save list without "BackGuiner" (`exe:012AD4`).
- The Greek β in unit names comes from the game's other font: a gap before it, also in the bar of a selected line, and thicker
  strokes are ruled, as in the prequel. In `weapon_note` a power bar shows behind the note on both discs.
- `exe:0126B4`, `exe:06C9E4`, `exe:06C9EC` show Japanese in this viewer only: they are parts of the memory card's title, which is
  English (checked in the saves). `exe:013FE8` and `exe:014034` start their first line at the left edge in this viewer only.
- `movies/*_cards`: while a card is at full strength the picture under the removed Japanese is filled in from the pixels above
  and below, so a thin line or a small detail may be missing or slightly smeared right behind or beside the English
  letters. In the first and last frame of a fade the English is a faint, dark shadow. Both are ruled (D22). An `issue` is
  Japanese that can still be read, or a picture torn in long streaks. In `MOV073` frame 234 the black strip at the bottom is
  the first line of the credits coming up. English names on a white flash are outlined, so they stay readable.

## Verdicts
One line per id: `id<TAB>ok|issue<TAB>what and where` (for an issue: which row, which text, what is wrong).
