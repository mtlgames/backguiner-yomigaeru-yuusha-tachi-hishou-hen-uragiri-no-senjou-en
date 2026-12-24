"""Puts English into the game's files: {id: text} in the notation of script/ -> {path on the disc: new bytes}.

Ids without a text keep the Japanese, so a half-translated game builds and runs. build.py calls files().
"""
import bpe
import disc
import engine
import extract
import gametext
import tak

TITLE_BYTES = 64  # the BIOS memory card screen shows 32 full-width characters
TITLE_BOX = "card_title"
# The title is put together (8002D360): HEAD with the part of the series and the number, then one of ENDS around it
TITLE_PARTS = {0x80068544: "exe:06C9EC", 0x80068548: "exe:0126B4", 0x8006854C: "exe:06C9E4"}  # pointer word: string
TITLE_HEAD, TITLE_ENDS = "exe:0126C0", ("exe:0126E0", "exe:0126EC")
# Windows of names (op 1B) and how large English needs them: x, y, w, h. The first is under a portrait at the top right,
# with an op 52 that erases it; the others are under the figures of the character introductions (TALK 46).
NAME_WINDOWS = {(220, 100, 84, 12): (192, 100, 112, 12), (16, 204, 84, 12): (16, 204, 112, 12),
                (224, 204, 84, 12): (192, 204, 112, 12), (120, 204, 84, 12): (104, 204, 112, 12)}
# Two introductions have three figures side by side: script -> {op 1B: its window}. The one in the middle is Natsumi Midorikawa.
TRIOS = {46: {0x471: (16, 204, 72, 12), 0x49F: (224, 204, 84, 12), 0x4CB: (104, 204, 104, 12),
              0xB50: (16, 204, 72, 12), 0xB80: (224, 204, 84, 12), 0xBAC: (104, 204, 104, 12)}}
LIST_WINDOWS = {(96,64, 120, 128): (72, 64, 176, 128)}  # op 1B too: the list of posters and its question
MAPS = range(101, 110)  # scripts of the floors the player walks through
# Elsewhere, windows with a place name over 192 pixels: script -> op 1A. None has a portrait at the top right, which the wide one
# covers. 241C, 3718 and 38E8 have short names, but nothing erases the wide window before them (241C: the one of the map the player
# just walked, 108): a narrow one would leave its end. An op 52 stands after those of 34 to 36. tools/fit.py names any other.
LONG_PLACES = {30: (0x113E, 0x17C1), 31: (0x255,), 34: (0x245, 0xD70), 35: (0x2499, 0x2BFE), 36: (0x128E, 0x1549),
               59: (0x20F5, 0x2207, 0x241C, 0x24F4, 0x2E24, 0x368A, 0x3718, 0x38E8)}
NAME_BYTES = extract.NAME - 1
WEAPONS, WEAPON_BYTES = 2, 8  # the unit menu (8003E220) puts four names with their colours into one %s of 0x50 bytes


def full_width(text: str) -> str:
    """ASCII as full-width Shift-JIS, for the BIOS screen. printf fields stay."""
    out, at = "", 0
    for field in [*gametext.FIELD.finditer(text), None]:
        part = text[at:field.start() if field else len(text)]
        out += "".join("\u3000" if c == " " else {'"': "\u201d", "'": "\u2019"}.get(c, chr(ord(c) + 0xFEE0))
                       if " " <= c < "\x7f" else c for c in part)
        if field:
            out, at = out + field[0], field.end()
    return out


def encode(text: str, box: str) -> bytes:
    return gametext.encode(gametext.english(text) if box != TITLE_BOX else full_width(text))


def titles(texts: dict[str, str]) -> list[str]:
    """Save titles that are too long for the BIOS screen, put together from `texts` as the game does it."""
    rows, digits = extract.load(), b"0000"  # two full-width digits

    def raw(name):
        return encode(texts[name], TITLE_BOX) if name in texts else gametext.encode(rows[name]["jp"])

    def fill(form, *values):
        for value in values:
            form = form.replace(b"%s", value, 1)
        return form

    # the first part, the prequel, has nine chapters: one digit
    found = {fill(raw(end), fill(raw(TITLE_HEAD), raw(part), digits), digits[:2] if n == 0 else digits)
             for end in TITLE_ENDS for n, part in enumerate(TITLE_PARTS.values())}
    return [f"save title of {len(t)} bytes, at most {TITLE_BYTES}: {t.decode('cp932')}" for t in sorted(found) if len(t) > TITLE_BYTES]


def wider(script: bytes, number: int) -> bytes:
    """Windows of the script (game's number) that English needs wider: (op, its first bytes, new ones).

    Op 1B opens a name's window: 112 pixels instead of 84, for "Superintendent Suda". Op 52 erases one, frame included.
    Op 1A opens a preset: on the maps the building and the room share a line, in preset 2 (engine.asm); so do long places."""
    swaps = [(0x1A, (6,), (2,))]
    for old, new in (NAME_WINDOWS | LIST_WINDOWS).items():
        swaps += [(0x1B, old, new), (0x52, framed(old), framed(new))]
    out = bytearray(script)
    for ins in tak.parse(script)[2]:
        if ins.op == 0x1A and number not in MAPS and ins.off not in LONG_PLACES.get(number, ()):
            continue
        for op, old, new in swaps:
            if ins.op == op and tuple(value for _kind, value in ins.args[:len(old)]) == old:
                at = script.index(bytes(old), ins.off + 1, ins.off + ins.length)
                out[at:at + len(old)] = bytes(TRIOS.get(number, {}).get(ins.off, new))
    return bytes(out)


def framed(window: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    x, y, w, h = window
    return x - 8, y - 8, w + 16, h + 16


def paired(number: int, script: bytes, original: bytes) -> list[tuple[tak.Ins, tak.Ins | None]]:
    """The instructions of a script of either build beside the original's; None beside a name that talk() added."""
    new, old = tak.parse(script)[2], tak.parse(original)[2]
    if len(new) != len(old):
        for off in sorted((o for n, o in extract.MISSED_NAMES if n == number), reverse=True):
            old.insert(next(k for k, ins in enumerate(old) if ins.off == off), None)
    return list(zip(new, old, strict=True))


def talk(texts: dict[str, str]) -> bytes | None:
    """DATA/TALK.BPE with the lines and speaker names in `texts`."""
    data = (disc.tree(1) / "DATA/TALK.BPE").read_bytes()
    items = [data[o:o + s] for o, s in bpe.entries(data)]
    speakers = {row["jp"]: texts[i] for i, row in extract.load().items() if i.startswith("spk:") and i in texts}
    changed = False
    for index, raw in enumerate(items):
        if not raw:
            continue
        script, new = bpe.decompress(raw) if bpe.is_block(raw) else raw, {}
        for ins in tak.parse(script)[2]:
            text = texts.get(f"{index + 1:03d}:{ins.off:04x}")
            if ins.op == 0x59:
                text = speakers.get(gametext.decode(ins.args[-1][1][:-1]))
            if ins.op in tak.TEXT_OPS and text is not None:
                new[ins.off] = encode(text, "")
        if new:
            missed = {off: tak.speaker(encode(speakers.get(name, name), ""))
                      for (number, off), name in extract.MISSED_NAMES.items() if number == index + 1}
            script = tak.build(wider(script, index + 1), new, missed)
            items[index] = bpe.compress(script)
            if max(len(script), len(items[index])) > engine.SCRIPT_BUFFER:
                raise ValueError(f"script {index + 1:03d} grew to {len(script):#x} bytes ({len(items[index]):#x} packed): "
                                 f"the buffer holds {engine.SCRIPT_BUFFER:#x}")
            changed = True
    return bpe.pack(items, 0x800) if changed else None


def status(texts: dict[str, str], strings: engine.Strings) -> bytes | None:
    """DATA/STATUS.BPE with the names in `texts`. One over 16 bytes (a weapon: 8) goes to the engine's string table."""
    data = (disc.tree(1) / "DATA/STATUS.BPE").read_bytes()
    items = [data[o:o + s] for o, s in bpe.entries(data)]
    tables = [bytearray(bpe.decompress(r) if bpe.is_block(r) else r) for r in items]
    changed = set()
    for name, _kind, field in extract.names(tables):
        if name not in texts:
            continue
        table, record = int(name[3]), int(name[5:])
        raw = encode(texts[name], "")
        if len(raw) > (WEAPON_BYTES if table == WEAPONS else NAME_BYTES):
            raw = strings.add(raw)
        at = record * extract.RECORDS[table][0]
        tables[table][at:at + len(field)] = raw.ljust(len(field), b"\0")
        changed.add(table)
    for t in changed:
        items[t] = bpe.compress(bytes(tables[t])) if bpe.is_block(items[t]) else bytes(tables[t])
    return bpe.pack(items, 4 if any(o % 0x800 for o, _s in bpe.entries(data)) else 0x800) if changed else None


def files(texts: dict[str, str]) -> dict[str, bytes]:
    """Every changed file but the EXE's name, which differs per disc: it is under "EXE"."""
    rows, strings = extract.load(), engine.Strings()
    out = {"DATA/STATUS.BPE": status(texts, strings), "DATA/TALK.BPE": talk(texts)}
    exe, parts = {}, {}
    if bad := titles(texts):
        raise ValueError("; ".join(bad))
    for word, name in TITLE_PARTS.items():  # the console draws them, so a code of the engine is no use: move the pointer
        if name in texts:
            parts[word] = encode(texts[name], TITLE_BOX)
    for name, text in texts.items():
        if name.startswith("exe:") and name not in TITLE_PARTS.values():
            exe[0x80000000 + int(name[4:], 16)] = encode(text, rows[name]["box"])
    out["EXE"] = engine.build(extract.exe_bytes(), exe, strings, parts)
    return {path: data for path, data in out.items() if data is not None}
