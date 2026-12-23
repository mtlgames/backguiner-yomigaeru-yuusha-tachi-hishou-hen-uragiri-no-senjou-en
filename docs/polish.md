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
- [ ] `sta2:148` "Bio-Missile", `sta2:163` "Beam Whip", `sta2:164` "Earth Slash" without their owners' names: the weapon list has 96 px;
  "Gertkanone Missile" and "Marcus Beam Whip" need 98, "Marcus Earth Slash" 103. Phase 7: see whether the column can gain 8 px (D4: engine
  work before shortening; unit menu and equipment); then the full names on all discs (D15), or the reason here.
- [x] The review of the whole phase (2026-12-23): one Important, the logo card of the opening, fixed. Of its Minors: staff cards' strokes and
  frames, five subtitles, and the shared lines `exe:014740`, `exe:014824`, `068:033d`, `068:050f` (now as on disc 3) applied.
- [ ] 95 of the 369 subtitles run at 15 to 17 characters a second (none faster). Phase 7: let those stay longer where the next voice leaves room.

Minors of the five chapters read again after those changes (2026-12-23; full notes in `work/qa/story/reports/`). Settle them together in phase 7,
check the widths, run `tools/storypass.py` once; what disc 3 shows too must change there as well (D15):

- [ ] `034:3120` "the Fujino affair" (Fujino is a corps, not a place). `062:0793` "would mean that they, too, had abandoned Captain Segawa".
- [ ] `MOV049:03` "Everyone in the Mobile Unit,[n]please, go out there too!" `MOV048:23` "She's not the captain anymore."
- [ ] `034:3a50` Shizuku: "How the hell [pause]do ya know my name!?"
- [ ] `065:2885`, `065:2a40` the Maintenance Chief's "ya". `065:23c6` Kaname's voice, and "hand-to-hand" is missing. `065:1474` "Oh. Is that so..."
- [ ] `MOV070:14` "On that signal, we withdraw at once." `018:0c36` "At once. I shall see to the rest without fail."
- [ ] `MOV069:05` "Know him, Suzune?" is clipped, but "You know him, Suzune!?" runs at 18 characters a second: only if it can stay on longer.
- [ ] `MOV075:27` "As for me, I hear I am to take[n]the final Guiner form."
- [ ] `exe:0141F8` a space before the number. `exe:06C950` "Hah!" (Maiko shares it with Lucita). `exe:011260` "Sorry, hon! I can't move anymore."
- [ ] `exe:0120A8` Nanami's profile: "as its newest member" is no longer true here (Maiko joins in chapter 10); the Japanese says "a rookie".
- [x] `sta0:040`-`042` "Tomoe", "Kaname", "Shizuku" without their family names: kept, the unit column has 80 px ("Kaname Yashiro" needs 82) and
  the full name stands in the pilot column beside it (`script/glossary_ok.txt`).
- [x] `sta1:029` "Police Officer", `sta1:030` "Ground Soldier", `exe:01048C` "Armored Troopers": kept, the boxes hold no more
  (`script/glossary_ok.txt`), and disc 3 has the same.
- [x] `103:0d1f` "Segawa & Minato's Room" without the given names: kept, the caption has 146 px and the full names need 203.
- [x] `012:105f` "Commanders" for "Enemy commanders": kept, the line has 288 px.
