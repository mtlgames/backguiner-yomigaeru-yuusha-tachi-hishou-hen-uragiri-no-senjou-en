# The script files

`tools/extract.py` writes `script/` from the disc and keeps English that is already there (by id; it stops if the
Japanese of a translated row would change). `tests/test_extract.py` proves that the Japanese column encodes back to the
original bytes and that no text is left out. The codec is `tools/gametext.py`. Same format as the prequel's.

| File | Rows | Content |
|---|---|---|
| `script/talk/NNN.tsv` (53 files) | 2684 | event script NNN (the game's number, file index + 1): messages, captions, choices, objectives |
| `script/speakers.tsv` | 44 | speaker names; each stands for every op 59 with that name (1928) |
| `script/exe.tsv` | 600 | menus, battle quotes, profiles, replay lists, memory card, forecast |
| `script/status.tsv` | 320 | unit, pilot and weapon names |
| `script/keep_jp.txt` | 43 | ids that stay Japanese with the reason: the developers' menus 120, 121 |

Columns, tab-separated, no quoting: `id`, `box`, `speaker`, `en`, `jp`. `jp` is last because a file-edit tool drops the
tab of an empty last column. Ids: `054:02b7` = script and offset of the instruction in the original file,
`exe:014364` = address, `sta1:012` = table and record, `spk:03`. `tools/debug/view.py` takes the same ids (not `spk`).

`box` is the window a text is drawn in; `docs/boxes.tsv` has its size in the English game, a shot and what else stands in it, and
`tools/fit.py` checks every line against it (`tools/fit.py ID "draft"` lays one out). Scripts: `talk` (after a speaker name),
`win0`-`win6` (window preset opened before it), `name`, `caption`, `place`, `choice`, `unit_choice`, `poster`, `upgrade` and the
like, `print`. EXE strings: the screen, under the prequel's names for the same boxes. `speaker` of EXE lines comes from the game's own
tables (`docs/re/text.md` §Who says a line). Where the original forgot to change the name plate, `extract.MISSED_NAMES` has
the right speaker; the build has to add the name (as in the prequel, its D28).

## Codes in the text
Everything in `[...]` is a code; all other characters are what the player sees. Commas, `#`, `$`, `&` and the like are
written as they are: the encoder adds the game's escape.

| Code | Game | Meaning |
|---|---|---|
| `[n]` | `@` | new line |
| `[wait]` | `_` | waits for the button; ends a message |
| `[pause]` | `,` | waits half a second or for a button |
| `[clear]` `[home]` `[cr]` `[cleareol]` `[clearline]` | `$C $R $A $K $L` | clear the window, move the pen, clear part of a line |
| `[cell16]` `[cell12]` | `$[` `$]` | the window's cell becomes 16 or 12 px (new in this game) |
| `[c:X]` | `#X` | text colour 0-F; `[c:F]` is the usual one; `[c:%c]` is filled in by the code |
| `[type:X]` `[bg:X]` `[ink2:X]` | `$TX $BX $SX` | typing sound, background colour, second glyph colour |
| `[half]` `[/half]` | `[` `]` | spaces are 8 px wide in between |
| `[wide]` `[/wide]` | `{` `}` | digits are drawn full-width in between |
| `[f1000]` `[/f1000]` | `<` `>` | bold: letters are one pixel wider |
| `[&]` | `&` | escape before a character that needs none (`[&]%%` = a drawn %) |
| `[lb]` `[rb]` | `&[` `&]` | a drawn square bracket |
| `[1D]` | that byte | any other byte: glyphs such as the arrows 1C and 1D |

Codes of the English engine (`docs/re/engine.md`), only in the `en` column:

| Code | Meaning |
|---|---|
| `[vwf]` `[mono]` | from here on the proportional font, or the game's own 8 px one (capitals and digits). A text with a lowercase letter starts proportional; one without gets `[vwf]` from the encoder unless it says `[mono]` |
| `[x:N]` | moves the pen to pixel N of the window, to line up a column; the text before it must end there or earlier |
| `[str:N]` | string N of the engine's table; the build writes it, not a translator |

`%d`, `%s`, `%-40s` are printf fields: keep them, in the same order.
