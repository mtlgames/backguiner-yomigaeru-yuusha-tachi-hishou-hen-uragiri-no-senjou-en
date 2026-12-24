# Bugs

Tick `- [x]` with what was done once re-checked. `tools/release.py` needs every line ticked.

## 2026-12-24 agent playtest of the release candidate
Ten playtesters (`docs/playtester-brief.md`) played chapters 10 to 18, the ending and the menus on the discs of phase 8 (sha1 52f29b8c0e4a,
c808c65bf8d4), with `tools/debug/cheat.lua` in the chapters. The fixes are in the discs of v1.0. Evidence: `work/playtest/rc1/`, `rc2/`.

### Blockers
- [x] c16 step 0145: after Grobex's Ranbil No. 6 an enemy "Mizuha" came instead of the Final Ranbil, again and again, so he could not be
  beaten. A branch on several flags (`016:0d43`, op 0A) kept its old target when the English text moved: `tak.targets()` took argument 1, but
  the target of 09-0C is the last one (`docs/re/scripts.md`). Played again on the fixed build (`rc2/c16`, sha1 2ad33af73dd5): the Final
  Ranbil comes and falls, STAGE CLEAR, `MOV066`, saved as chapter 17.
- [x] Found with it, not by a playtester: in chapter 11 the security guard, shown a pilot's disc, crashed the game (`061:32b7`, op 0C, the
  same cause). Fixed; the new scene `posters` plays it, on the old candidate it stops at BFC00000. Every script of both discs was swept
  for arguments that look like code and are not known as targets: no third case.

### Layout and pictures
- [x] Found by the visual review after the fixes: the chants of the weapons stood flush left where the original centres them. Fixed
  (`exe:0146F4` to `exe:014850`), seen in a battle.
- [x] c11 0066: "Fierce Airport Battle!" on the chapter card read "Eierce". Fixed: the F of the title font gets a shorter foot
  (`tools/redraw.py`), also on the cards of chapters 6 and 10.
- [x] c16 0097: `MOV064` "Three Days Later", a white stroke of the Japanese card under "La". Fixed: wider box in `movies/cards.tsv`.
- [x] rc2 c16 0033: `MOV066` "Off the Coast of Shizuoka", the kanji of the Japanese card showed in blue for a frame while it faded in, and
  faint streaks after that. Fixed in `movies/cards.tsv`: the fade was set weaker than it is (10 frames for 9), and the mask is wider.
- [x] c15 0010: "Mt." and "Fuji" on two lines (`035:3758`). Fixed; no other name is split like that.
- [x] c18 0022: "Self-Repair" stood left in its window. Fixed: centred, and "Synchro Down" (`exe:0145F0`, `exe:0145C8`).
- [x] c12 0137: "BP Cost" stands 4 px further left for Burning than for Synchro: kept (`exe:0143D0`, `exe:014424`, `exe:014460`). The Guiner
  Change costs 100 in the same column; tried 4 px further right, the review read "BP Cost100".
- [x] c12 0122, c17 0039: "Expected Damage" touches the row "LV EXP" when the unit's window is at the bottom: the original's windows, same places.

### Wording
- [x] c13 0124: Natsumi's jealous remark about Shin and Suzune was her own memory in the English (`MOV053:26`). Now "You two sure don't look
  like strangers to me."
- [x] c13 0052: "You're down." before an invitation (`MOV051:01`). Now "You're feeling low."
- [x] c13 0059: "That's dangerous. The keys are still in it." (`MOV052:01`). Now "How careless. They left the keys in it."
- [x] c14 0078: "The flow of the field lies in the old capital" (`035:281d`). Now "The mystic currents lead to the old capital".
- [x] c14 0062: "Restore defaults? Restore / Redo": the second goes back without a change (`exe:0145A0`). Now "Go back".
- [x] c15 0111: the warning comes once for each valve with its own number, the English spoke of all (`015:0aee`). Now "an emergency valve".
- [x] c16 0013: "a little adventurous" for a risky plan (`066:0a6b`). Now "a little risky".
- [x] cmenus 0068: "HP Restored 300" before anything was healed (`exe:0148E8`, `exe:014978`). Now "HP Recovery".
- [x] cmenus 0023: "Whose introduction do you want?" beside "Which event / track would you like to ..." (`exe:013160`). Now "Which character
  would you like to see?"

### Kept
- [x] c14 0143: Beckers beaten, and GAME OVER came without Suzune's warning (`014:09a1`): the script shows it on a condition of its own (op 18
  at 0973). Script 014 on the discs has the original's instructions, arguments and jumps, only its text differs; so do all others
  (1,960 jumps compared by instruction), but for window sizes. Not replayed on the original.
- [x] c10 0085: "Shizuku & Eri" over "Hey! Eri!" (`034:25c9`): the original's plate.
- [x] c11 0102: "Air Force Soldier" beside "Air Self-Defense Force" (`spk:21`, `sta1:032`): 空自 is the short form too, the glossary's word.
- [x] c15 0055: "Rigolz attacks!" (`exe:06CB68`): Rigolz stands there as the pilot's name, as in the Japanese.
- [x] c15 0059: "Ground Soldier attacks!" (`sta1:030`): ruled in `docs/polish.md`, the box holds no more.
