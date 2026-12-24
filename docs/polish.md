# Polish

Minor review notes. Phase 7 needs every line ticked: applied, or declined with the reason. The batch reviews of phase 6 (11
batches: chapters 10-18, names, battle lines, subtitles; 2026-12-23) had no Critical, about 25 Important and 90 Minors. All
Important ones and nearly all Minors were applied. Not applied:

- [x] `exe:010440`, `exe:013160`, `exe:013584`, `exe:0133FC` and other titles, `exe:011AB0`, `exe:06C970`, `exe:011D3C`, `110:*` ("Napalm
  Rockets +2", "Need P-Modules"), `066:2d5a`, `003:0ccb`, `sta1:031`, `sta2:130`, `sta2:143`, `sta2:146`: declined, the same text is on disc 3 or in
  the prequel and must read the same there (D10, D15). None of them is an error.
- [x] `exe:0126C0` save title without "Data": kept, the console's title field is full (D19).
- [x] About 15 wording notes of the story pass on chapters 1-9 (`001`-`009`, `030`-`032`, `054`-`059`): declined, that text is the prequel's
  finished patch, reviewed and played there (D10).
- [x] `sta2:148` "Bio-Missile", `sta2:163` "Beam Whip", `sta2:164` "Earth Slash" without their owners' names: declined. The weapons
  themselves are named in full; left out is the owner, which the Japanese adds in small letters. The owner's name heads the page that lists
  the weapons (`work/states/marker1/status_weapons.png`). The unit menu could be made wider, but on that page the next column starts at
  pixel 104, right behind "Marcus Earth Slash" (103), and disc 3 has the same records and its own engine (D15).
- [x] The review of the whole phase (2026-12-23): one Important, the logo card of the opening, fixed. Of its Minors: staff cards' strokes and
  frames, five subtitles, and the shared lines `exe:014740`, `exe:014824`, `068:033d`, `068:050f` (now as on disc 3) applied.
- [x] 95 of the 369 subtitles ran at 15 to 17 characters a second (none faster): 54 now stay longer, up to 0.8 s, and 54 are left at that
  speed, because the next voice follows at once.

Minors of the five chapters read again after those changes (2026-12-23; full notes in `work/qa/story/reports/`). Settled in phase 7;
what disc 3 shows too must change there as well (D15, list in `docs/status.md`):

- [x] `034:3120` "the Fujino affair" (Fujino is a corps, not a place). `062:0793` "would mean they, too, abandoned Captain Segawa": applied.
- [x] `MOV049:03` "Mobile Unit, please go out there as well!" (the longer proposal ran at 18 characters a second). `MOV048:23` "She's not the
  captain anymore.": applied.
- [x] `034:3a50` Shizuku: "How the hell [pause]do ya know my name!?": applied.
- [x] `065:23c6` Kaname's voice and "hand-to-hand", `065:1474` "Oh. Is that so...": applied. `065:2885`, `065:2a40` the Maintenance Chief's
  "ya": declined, the same two prompts stand in 11 and 7 scripts, some spoken by others, and on disc 3.
- [x] `MOV070:14` "On that signal, we withdraw at once." `018:0c36` "At once. I shall see to the rest without fail.": applied.
- [x] `MOV069:05` "Know him, Suzune?": kept. The next voice follows after 0.1 s, so "You know him, Suzune!?" would run at 18 characters a second.
- [x] `MOV075:27` "As for me, I hear I am to take[n]the final Guiner form.": applied.
- [x] `exe:0141F8` a space before the number, `exe:011260` "Sorry, hon! I can't move anymore.": applied. `exe:06C950` "Heh." kept: フッ is a
  quiet snort, and Maiko says it too.
- [x] `exe:0120A8` Nanami's profile: "as a rookie" (Maiko joins in chapter 10, so she is no longer the newest member): applied.
- [x] Minors of the reading after these changes: `MOV048:10` "Please put the gun down", `MOV050:08` "fight now": applied. `exe:0136BC` "Awakening:"
  without "Chapter": kept, the line has 288 px and would need 314.
- [x] `sta0:040`-`042` "Tomoe", "Kaname", "Shizuku" without their family names: kept, the unit column has 80 px ("Kaname Yashiro" needs 82) and
  the full name stands in the pilot column beside it (`script/glossary_ok.txt`).
- [x] `sta1:029` "Police Officer", `sta1:030` "Ground Soldier", `exe:01048C` "Armored Troopers": kept, the boxes hold no more
  (`script/glossary_ok.txt`), and disc 3 has the same.
- [x] `103:0d1f` "Segawa & Minato's Room" without the given names: kept, the caption has 146 px and the full names need 203.
- [x] `012:105f` "Commanders" for "Enemy commanders": kept, the line has 288 px.

Findings of the visual QA (phase 8, 2026-12-23) that were not applied; the others are fixed:

- [x] `006:22b3` "the Kisarazu Base" without the Maritime Self-Defense Force: kept, the window holds 4 lines and the defeat condition needs two.
- [x] `058:0c39` "As all-purpose humanoid mobile weapons go", `031:0f28` "Roger!" after the order, `sta2:057` "Arm Missiles", `exe:012B3C` "%d." for the
  chapter's number: kept, the prequel's or disc 3's text (D10, D15).
- [x] `107:036b` ends in a comma: kept, the name of the room is printed behind it.
- [x] `exe:012AD4` a cleared game in the save list says "Awakening Chapter" without "BackGuiner": kept, both need 167 px and the slot has 152.
- [x] `MOV073` frame 234, a black strip at the bottom: kept, the first line of the credits rises there and its Japanese is covered.
- [x] `MOV064:c1` a small light spot above the window behind "Later": first kept, then fixed after the playtest (`docs/bugs.md`): it was a
  stroke of the Japanese just outside the box in `movies/cards.tsv`. The lower edge of the roof still has a step behind "Days Later" while the
  card stands: kept (D22), the picture under the Japanese isn't on the disc.
- [x] `MOV066:c1` faint upright streaks in the water where the Japanese stood, partly behind the subtitle: kept (D22), hardly seen at zoom 2.
- [x] Minors of the story passes after the playtest: `MOV053:25`, `MOV053:26`, `MOV058:04`, `036:1049` applied. `exe:011BEC` Suzune's "Out of
  the waaay!" without a please: kept, the Japanese is as bare.
- [x] The weapons' chants (`exe:0146F4` to `exe:014850`) stood flush left where the original centres its lines: fixed after the playtest.
- [x] Card "Mizuha Appears" (stage 13), the M over a light unit; "Synchro" in the battle menu, green or red on the olive bar: kept, readable in
  the full shots, and the colours and the bar are the original's.
- [x] `MOV036`, `MOV064`: faint marks round the removed Japanese for a fraction of a second while a card fades: kept (D22). Wider masks and
  other tolerances were compared at zoom 2; they smear faces while the card stands.
- [x] `talk10` "for today," on a sheet: a misread, the script and the zoomed shot have a period.
- [x] `054:14cb` name plate Shizuku for the original's Shin: a slip of the original, corrected as in the prequel. `exe:013048` without a last
  period, `sta0:097` "Deltosβ", `sta2:133` "Dran Boogie": kept, as on disc 3 (D15).
- [x] Weapon list: the crossed-out figure stands close to the range (2 px) and to the next column (3 px): kept, English needs the room.
