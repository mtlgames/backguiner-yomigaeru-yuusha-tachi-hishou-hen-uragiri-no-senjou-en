# Back Guiner: Yomigaeru Yuusha-tachi - Hishou-hen "Uragiri no Senjou" English translation

Unofficial English fan translation of **Back Guiner: Yomigaeru Yuusha-tachi - Hishou-hen "Uragiri no Senjou"** (PlayStation,
Ving, 1998), discs 1 and 2: the source text and tools that build the patch. In English: *Back Guiner: The Heroes Reborn -
Soaring Chapter "Battlefield of Betrayal"*. It goes on where the
[Awakening Chapter](https://github.com/mtlgames/backguiner-yomigaeru-yuusha-tachi-kakusei-hen-guiner-tensei-en) ends.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
or memory card helps most.

## Translation status

| Part | Status |
|---|---|
| Story, adventure mode, battle dialogue | Translated |
| Menus, help texts, units, weapons, profiles, system messages | Translated |
| Movies | English subtitles; cards and captions translated |
| Title screen, logos, chapter cards | Translated (signs and markings inside the art stay Japanese) |
| Credits | Translated |
| Songs | Not subtitled |
| Voices | Japanese |

Tested in PCSX-Redux with a Japanese BIOS: all nine chapters (10 to 18), the ending and the menus were played by AI playtesters, the
chapters one by one with a cheat that shortens the battles. Not tested on a real console.

Known issues: a few movie lines understood by ear and the readings of some staff names are best guesses. In the opening, the title
logo fades in a little less smoothly than the original's, and small smears show for a moment where Japanese lettering stood on
moving pictures. See also [Issues](../../issues).

**Three discs:** the game has a third disc, the Service Disc, with a digest of the Awakening Chapter. It has
[its own patch](https://github.com/mtlgames/backguiner-yomigaeru-yuusha-tachi-service-disc-en). Discs 1 and 2 are complete without it.
The game asks for disc 2 after chapter 13. PCSX-Redux doesn't take a new disc there, with the Japanese discs either: save when the
game offers it, start disc 2, load that save.

## The discs it needs

| Disc (Japan), one MODE2/2352 track | Size | CRC32 | SHA-1 |
|---|---|---|---|
| Disc 1 | 738,024,672 bytes | `38AA0173` | `5600903d511872086f039e58a9b50fda44f602f8` |
| Disc 2 | 705,816,384 bytes | `9DF4CDDD` | `c7b2fa82bc914ff70280e6105a993acc072db37a` |

Memory card saves of the Japanese version work with the patch. Savestates don't: they hold the old text and code, so start
from a fresh boot.

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `movies/`, `graphics/` | Movie subtitles, cards and credits; the redrawn pictures. |
| `glossary.md` | Binding names, terms and style rules. |
| `build.py`, `tools/` | Python build chain: extract, insert, lint, emulator QA, release. |
| `tests/` | Tests (those that need the discs skip when they are absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched discs

Needs Python 3.12+ and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/backguiner-yomigaeru-yuusha-tachi-hishou-hen-uragiri-no-senjou-en
cd backguiner-yomigaeru-yuusha-tachi-hishou-hen-uragiri-no-senjou-en
pip install unicorn numpy pillow capstone
# copy both discs (.bin and .cue) to rom/, named as in rom.sha1; the build refuses any other dump
python -X utf8 build.py                                # -> build/backguiner2_en_disc1.cue and _disc2.cue
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Ving's and is included only so
the translation can be checked against it. Back Guiner is (c) 1998 Ving; this project is not affiliated with them.
Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
