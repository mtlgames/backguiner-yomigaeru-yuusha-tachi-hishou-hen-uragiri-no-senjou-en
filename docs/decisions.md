# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D9 come from the owner's standing answers for unattended runs (harness prompt, 2026-12-23).

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-23 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western name order (given name first). |
| D2 | 2026-12-23 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. |
| D3 | 2026-12-23 | Credits | stay Japanese, translate | English. |
| D4 | 2026-12-23 | Abbreviations | engine work first (default), abbreviate | Skill default: full names and terms, engine work before shortening. |
| D5 | 2026-12-23 | Graphics text left in Japanese | none (default), list | None: translate all of it (titles, menus, banners, cards). Keep the Japanese logo only if it has no official English version. |
| D6 | 2026-12-23 | Specs and plans | need approval, pre-approved | Pre-approved; keep going through every checkpoint. |
| D7 | 2026-12-23 | Existing saves or states | any the user has | None provided; build the debug tool as usual. |
| D8 | 2026-12-23 | Review agent | agent[:model[:effort]] | `claude:claude-opus-5-6:high`, through the skill's `scripts/review_agent.py` (harness setting). |
| D9 | 2026-12-23 | Publishing | - | Commit and push to main. Never run `gh release create`, never change the repo's visibility: the run ends at a built and verified release zip. |
| D10 | 2026-12-23 | Names shared with the prequel (pre-approved) | decide again, follow Kakusei-hen | Follow the glossary of our Kakusei-hen translation, so both games read as one story. Change a spelling only if these discs show an official one, and note it here. |
| D11 | 2026-12-23 | The third disc (SLPS-01448, digest of the prequel; we have no dump) (pre-approved) | wait for a dump, go on without | Go on with discs 1 and 2. Text on them that belongs to the digest is translated all the same: nearly all of it is the prequel's, already done. |
| D12 | 2026-12-23 | Markings inside the art (survey rows G35, G36: 特機/特警 on robots, the print of an ID card) (pre-approved) | redraw, keep | Kept, as in the prequel (its D16): scenery, not information. |
| D13 | 2026-12-23 | Text engine (pre-approved) | new one, port the prequel's | The prequel's engine and font, so both games look alike. Windows wider where full words and names need it: `docs/re/engine.md` §Wider windows. |
| D14 | 2026-12-23 | Pop-ups, new-game and option menus (pre-approved) | abbreviate, widen | Widened (follows D4). |
