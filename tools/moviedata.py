"""The English for the movies as tools/asm/movies.asm reads it, from movies/*.tsv and graphics/en/movies/*.png.

    python -X utf8 tools/moviedata.py      sizes of the cards, and what all of it takes in the executable

layout(address) gives the block that starts at `address` (all little-endian, all frames from 0, 15 a second):
  movie table  COUNT * u32: address of the movie's record, 0 = nothing to draw
  pairs        128 * 2 bytes: what the text bytes 80 to FF stand for
  movie        u32 subtitles, u32 cards, u32 credits (0 = none)
  subtitle     s16 first frame, s16 last, u32 text. In order; END closes the list
  card         s16 first, s16 last, u32 packed picture. In order, GAP frames apart; END closes the list
  credits      u32 lines, s16 first frame without them, u16 0, u32 points, u32 colours (8 * r, g, b, 0)
  line         s16 middle row in the strip, u8 colour of the left half of the screen, u8 of the right half, u32 text
  point        s16 frame, s16 row, u16 rows a frame (8.8), u16 strength (0-256); END closes the list
  text         letters and pairs; 1 y x moves the pen; 0 ends it

A card's picture is unpacked (pack()) into scratch memory before the card comes. Its head, u16 each, offsets from its start:
  +0  strengths of the English, u8 a frame, 0-255
  +2  strengths of the Japanese to take out of the mixture, u8 a frame, 0 = fill it instead. Offset 0: always filled
  +4  fill, +6 taking out, +8 English (logo only): each 20 offsets, one a strip of 16 columns. Offset 0: the card has none
  +10 logo's codes: u8 strength, r, g, b each; +12 their number
  +14 colours of the Japanese logo: r, g, b, 0 each; +16 their number
  +18 1 = the fill is the colour of the frame's top left corner, 0 = straight lines from above to below
  +20 the letters (text only; offset 0: logo): columns of 4-bit levels, low half first, with an empty border of a pixel
  +22 their first column on the screen, +24 first row, +26 columns, +28 rows
  +30 u8 r, g, b, 0 of the letters
  +34 16 * u8 strength of the dark edge by level, 16 * u8 of the letters
A strip is 16 columns, each u8 number of spans, then the spans from the top:
  fill        u8 first row of the run of Japanese, u8 rows, u8 row of the run where the filling starts, u8 rows to fill
  the others  u8 first row, u8 rows, a code or colour number for each
"""
import struct
from collections import Counter
from functools import cache

import numpy as np
from PIL import Image

import font
import movtext

COUNT = 76  # movies are numbered 33 to 75
FPS = 15
END = 0x7FFF
FAR = 0x7000  # row of the line after the last
ROWS = {1: (15,), 2: (1, 15)}  # subtitle lines in the bitmap, by their number
MOST = 300  # pixels a line
STRIPS = 20
GAP = 6  # frames before a card in which the engine prepares it, a step a frame
HEAD = 68
LEVELS = 8  # of the letters, at most 12 (movies.asm: card_table); 16 took 3 KB more
WINDOW, SHORT, LONG = 0x800, 3, 34  # pack(): how far back, shortest and longest repeat
# Scratch memory behind the player's buffers (docs/re/engine.md). Cards may use what the movie leaves of the rest
SCRATCH = 0xA600
STATE_SIZE, BITS_SIZE, SLOTS_SIZE = 0xA0, 0x8C0, 0x1E00  # movies.asm: STATE, INK_BITS and EDGE_BITS, SLOT_BITS


class Block:
    """Bytes that will lie at `base`; add() returns the address of what it appends."""

    def __init__(self, base: int):
        self.base, self.data = base, bytearray()

    def add(self, raw: bytes, align: int = 4) -> int:
        self.data += bytes(-len(self.data) % align)
        self.data += raw
        return self.base + len(self.data) - len(raw)


def pack(raw: bytes) -> bytes:
    """u16 size, then groups of a flag byte (lowest bit first) and eight items: 1 = a byte, 0 = a repeat, u16 of
    (distance - 1) << 5 | (length - SHORT). The cheapest choice of items, found from the end."""
    n = len(raw)
    heads: dict[bytes, list[int]] = {}
    best: list[tuple[int, int]] = [(0, 0)] * n  # longest repeat at each place: (length, distance)
    for at in range(n):
        key = raw[at:at + SHORT]
        if len(key) == SHORT:
            seen = heads.setdefault(key, [])
            length, distance = 0, 0
            for old in reversed(seen):
                if at - old > WINDOW:
                    break
                if raw[old:old + length + 1] != raw[at:at + length + 1]:
                    continue
                k = length
                while k < LONG and at + k < n and raw[old + k] == raw[at + k]:
                    k += 1
                if k > length:
                    length, distance = k, at - old
                if length == LONG:
                    break
            best[at] = length, distance
            seen.append(at)
    cost, step = [0] * (n + 1), [1] * n
    for at in range(n - 1, -1, -1):
        cost[at] = cost[at + 1] + 9
        for length in range(SHORT, best[at][0] + 1):
            if (c := cost[at + length] + 17) < cost[at]:
                cost[at], step[at] = c, length
    out, at = bytearray(struct.pack("<H", n)), 0
    while at < n:
        flags, items = 0, bytearray()
        for bit in range(8):
            if at < n:
                if step[at] == 1:
                    flags |= 1 << bit
                    items.append(raw[at])
                else:
                    items += struct.pack("<H", (best[at][1] - 1) << 5 | step[at] - SHORT)
                at += step[at]
        out.append(flags)
        out += items
    return bytes(out)


def unpack(data: bytes) -> bytes:
    size, at, out = struct.unpack_from("<H", data)[0], 2, bytearray()
    while len(out) < size:
        flags, at = data[at], at + 1
        for bit in range(8):
            if len(out) == size:
                break
            if flags >> bit & 1:
                out.append(data[at])
                at += 1
            else:
                item = struct.unpack_from("<H", data, at)[0]
                at += 2
                for _ in range((item & 31) + SHORT):
                    out.append(out[-1 - (item >> 5)])
    return bytes(out)


def pen(y: int, x: int, text: str) -> bytes:
    return bytes((1, y, x)) + text.encode("ascii")


def width(text: str, widths: dict[str, int]) -> int:
    return sum(widths[c] for c in text) - 1


def subtitle(text: str, widths: dict[str, int]) -> bytes:
    widths = {c: w + 1 for c, w in widths.items()}  # the engine draws subtitles in bold
    lines = text.split("[n]")
    if max(width(t, widths) for t in lines) > MOST or len(lines) not in ROWS:
        raise ValueError(f"subtitle too large: {text!r}")
    return b"".join(pen(y, (movtext.W - width(t, widths)) // 2, t) for y, t in zip(ROWS[len(lines)], lines)) + b"\0"


def spans(rows: list[dict[str, str]]) -> list[tuple[int, int, str]]:
    """[(first frame, last frame, text)] of one movie's subtitles; a line gives way to the next one."""
    out = []
    for r in rows:
        first, last = round(float(r["start"]) * FPS), round(float(r["end"]) * FPS) - 1
        if last < first or out and first <= out[-1][1]:
            raise ValueError(f"{r['id']}: ends before it starts or overlaps the line before")
        out.append((first, last, r["en"]))
    return out


def tokens(text: bytes) -> list[int]:
    """The bytes of a text; the place the pen moves to is not text: negative."""
    out, at = [], 0
    while at < len(text):
        out.append(text[at])
        if text[at] == 1:
            out += [-1 - text[at + 1], -1 - text[at + 2]]
            at += 2
        at += 1
    return out


def join(text: list[int], a: int, b: int, number: int) -> list[int]:
    out, at = [], 0
    while at < len(text):
        if text[at] == a and at + 1 < len(text) and text[at + 1] == b:
            out.append(number)
            at += 2
        else:
            out.append(text[at])
            at += 1
    return out


@cache
def pairs() -> tuple[bytes, dict[bytes, bytes]]:
    """(the table of 128 pairs, {text of layout(): the same with pairs}). The most frequent pair first; pairs may hold pairs."""
    widths = font.widths()
    raw = {subtitle(r["en"], widths) for r in movtext.table("subs.tsv")}
    raw |= {credit(r, widths) for r in movtext.table("credits.tsv")}
    order = sorted(raw)
    texts, table = [tokens(t) for t in order], b""
    for number in range(128, 256):
        count = Counter(p for t in texts for p in zip(t, t[1:]) if min(p) > 1)
        (a, b), _n = min(count.items(), key=lambda item: (-item[1], item[0]))
        texts = [join(t, a, b, number) for t in texts]
        table += bytes((a, b))
    return table, {t: bytes(v if v >= 0 else -1 - v for v in short) for t, short in zip(order, texts)}


def runs(column: np.ndarray) -> list[tuple[int, int]]:
    """[(first row, rows)] of the set pixels of a column."""
    edges = np.flatnonzero(np.diff(np.concatenate([[0], column.astype(np.int8), [0]])))
    return [(int(a), int(b - a)) for a, b in zip(edges[::2], edges[1::2])]


def strips(column) -> list[bytes]:
    """The 20 strips of a layer; `column(x)` gives its spans as bytes."""
    out = []
    for n in range(STRIPS):
        body = b""
        for x in range(16 * n, 16 * n + 16):
            found = column(x)
            body += bytes((len(found),)) + b"".join(found)
        out.append(body)
    return out


def layer(numbers: np.ndarray, there: np.ndarray) -> list[bytes]:
    return strips(lambda x: [bytes((y, n)) + numbers[y:y + n, x].tobytes() for y, n in runs(there[:, x])])


def fill(hidden: np.ndarray, keep: np.ndarray, flat: bool) -> list[bytes]:
    """Runs of `hidden`, without the pixels of `keep`, which solid English covers."""
    def column(x: int) -> list[bytes]:
        out = []
        for y, n in runs(hidden[:, x]):
            if not flat and (y < 1 or y + n >= movtext.H):
                raise ValueError(f"nothing to fill from at column {x}, rows {y} to {y + n - 1}")
            out += [bytes((y, n, at, some)) for at, some in runs(~keep[y:y + n, x])]
        return out
    return strips(column)


def letters(row: dict[str, str]) -> tuple[bytes, tuple[int, int, int, int], bytes]:
    """(4-bit levels by column, (first column, first row, columns, rows), strengths of edge and letters by level)."""
    ink = (np.asarray(movtext.picture(row)).astype(int) * (LEVELS - 1) + 127) // 255
    ys, xs = np.nonzero(ink)
    x0, x1, y0, y1 = xs.min() - 1, xs.max() + 2, ys.min() - 1, ys.max() + 2
    flat = ink[y0:y1, x0:x1].T.astype(np.uint8).tobytes()
    flat += bytes(len(flat) % 2)
    share = [min(255, 255 * n // (LEVELS - 1)) for n in range(16)]
    levels = bytes(round(v * movtext.EDGE_SHARE) for v in share) + bytes(share)
    return bytes(a | b << 4 for a, b in zip(flat[::2], flat[1::2])), tuple(map(int, (x0, y0, x1 - x0, y1 - y0))), levels


def reduced(pixels: np.ndarray, most: int) -> tuple[np.ndarray, np.ndarray]:
    """(number of each pixel's colour, colours) of a list of r, g, b."""
    im = Image.fromarray(pixels[None].astype(np.uint8)).quantize(most, Image.Quantize.MEDIANCUT, kmeans=3, dither=Image.Dither.NONE)
    numbers = np.asarray(im)[0]
    return numbers, np.array(im.getpalette()[:3 * (int(numbers.max()) + 1)]).reshape(-1, 3)


def logo_codes(row: dict[str, str]) -> tuple[np.ndarray, bytes]:
    """(code of every pixel, 0 = nothing; the codes): 24 colours in 8 strengths, as far as they occur."""
    rgba = np.asarray(movtext.picture(row)).astype(int)
    alpha = (rgba[..., 3] * 7 + 127) // 255
    on = alpha > 0
    both = np.zeros(alpha.shape, int)
    numbers, colours = reduced(rgba[on][:, :3], 24)
    both[on] = alpha[on] * 32 + numbers
    codes, numbers = np.unique(both, return_inverse=True)
    if len(codes) > 192:  # movies.asm: TABLE
        raise ValueError(f"{row['id']}: {len(codes)} codes")
    table = b"".join(bytes((v // 32 * 255 // 7, *colours[v % 32].tolist())) for v in codes.tolist())
    return numbers.reshape(alpha.shape).astype(np.uint8), table


@cache
def unpacked(name: str) -> bytes:
    """The picture of a card as the engine has it after unpacking."""
    row = next(r for r in movtext.cards() if r["id"] == name)
    logo, flat = row["layout"] == "logo", movtext.flat(row)
    hidden = np.asarray(Image.open(movtext.path(row, "_jp")).convert("L")) > 0
    frames, keep = range(int(row["first"]), int(row["last"]) + 1), np.zeros_like(hidden)
    block, head = Block(0), [0] * 15
    block.add(bytes(HEAD))
    ink, levels = (0, 0, 0), bytes(32)

    def add(layers: list[bytes]) -> int:
        return block.add(struct.pack(f"<{STRIPS}H", *[block.add(body, 1) for body in layers]), 2)

    head[0] = block.add(bytes(round(255 * movtext.english(row, n)) for n in frames), 1)
    if logo:
        numbers, codes = logo_codes(row)
        keep = np.isin(numbers, [n for n in range(len(codes) // 4) if codes[4 * n] == 255])
        out = [movtext.strength(row, n) for n in frames]
        head[1] = block.add(bytes(round(255 * k) if k < movtext.LOGO[1] else 0 for k in out), 1)
        there, look = movtext.outline(), movtext.look(row, movtext.decode(movtext.movie(row), frames[-1] + 1))
        colours = np.zeros(there.shape, np.uint8)
        colours[there], table = reduced(look[there].round(), 32)
        head[3], head[4] = add(layer(colours, there)), add(layer(numbers, numbers > 0))
        head[5], head[6] = block.add(codes), len(codes) // 4
        head[7], head[8] = block.add(b"".join(bytes((*c, 0)) for c in table.tolist())), len(table)
    else:
        nibbles, place, levels = letters(row)
        head[10:15] = block.add(nibbles), *place
        ink = movtext.ink(row)
    head[2], head[9] = add(fill(hidden, keep, flat)), int(flat)
    struct.pack_into("<15H4B32s", block.data, 0, *head, *ink, 0, levels)
    return bytes(block.data)


def room(movie: str) -> int:
    """Bytes for a card: the slots of the credits and the bitmaps of the subtitles take theirs only in movies that have them."""
    out = SCRATCH - STATE_SIZE
    if movie == movtext.CREDITS:
        return out - BITS_SIZE - SLOTS_SIZE
    return out - BITS_SIZE if any(movtext.movie(r) == movie for r in movtext.table("subs.tsv")) else out


@cache
def packed(name: str) -> bytes:
    row = next(r for r in movtext.cards() if r["id"] == name)
    raw = unpacked(name)
    columns, rows = struct.unpack_from("<2H", raw, 26)
    need = len(raw) + 3 + (columns + 2) * rows
    if need > room(movtext.movie(row)):
        raise ValueError(f"{name}: {need} bytes unpacked, room for {room(movtext.movie(row))}")
    return pack(raw)


def points(rows: list[dict[str, str]]) -> bytes:
    at, out = [(int(r["frame"]), int(r["row"]), int(r["strength"])) for r in rows], b""
    for (n, row, percent), following in zip(at, at[1:] + [None]):
        speed = (following[1] - row) / (following[0] - n) if following else 0
        out += struct.pack("<2h2H", n, row, round(speed * 256), round(256 * percent / 100))
    return out + struct.pack("<2h2H", END, 0, 0, 0)


def credit(r: dict[str, str], widths: dict[str, int]) -> bytes:
    """The text of a line of the credits."""
    if r["style"] != "pair":
        return pen(0, (movtext.W - width(r["en"], widths)) // 2, r["en"]) + b"\0"
    (left, right), half = r["en"].split(" | "), movtext.GAP // 2
    return pen(0, movtext.W // 2 - half - width(left, widths), left) + pen(0, movtext.W // 2 + half, right) + b"\0"


def credits(block: Block, movie: str, widths: dict[str, int], short: dict[bytes, bytes]) -> int:
    names, lines = list(movtext.COLOURS), []
    for r in movtext.table("credits.tsv"):
        if r["movie"] == movie:
            colours = (names.index("role"), names.index("pair")) if r["style"] == "pair" else (names.index(r["style"]),) * 2
            lines.append((int(r["row"]), *colours, block.add(short[credit(r, widths)], 1)))
    if lines != sorted(lines, key=lambda line: line[0]):
        raise ValueError(f"{movie}: credit lines out of order")
    table = b"".join(struct.pack("<h2BI", *line) for line in [*lines, (FAR, 0, 0, 0)])
    colours = b"".join(bytes((*movtext.COLOURS[n], 0)) for n in names).ljust(32, b"\0")
    scroll = [r for r in movtext.table("scroll.tsv") if r["movie"] == movie]
    return block.add(struct.pack("<I2h2I", block.add(table), int(scroll[-1]["frame"]), 0, block.add(points(scroll)), block.add(colours)))


def layout(address: int) -> bytes:
    block, widths, table = Block(address), font.widths(), [0] * COUNT
    block.add(bytes(4 * COUNT))
    two, short = pairs()
    block.add(two)
    subs, cards = movtext.table("subs.tsv"), movtext.cards()
    scrolling = {r["movie"] for r in movtext.table("credits.tsv")}
    for number in range(COUNT):
        movie = f"MOV{number:03d}"
        ours = lambda rows: [r for r in rows if r["id"].startswith(movie + ":")]  # noqa: E731
        record = [0, 0, 0]
        if lines := spans(ours(subs)):
            body = [struct.pack("<2hI", a, b, block.add(short[subtitle(text, widths)], 1)) for a, b, text in lines]
            record[0] = block.add(b"".join(body) + struct.pack("<2hI", END, END, 0))
        if here := ours(cards):
            if any(int(b["first"]) - int(a["last"]) <= GAP for a, b in zip(here, here[1:])):
                raise ValueError(f"{movie}: less than {GAP} frames between two cards")
            body = [struct.pack("<2hI", int(r["first"]), int(r["last"]), block.add(packed(r["id"]), 2)) for r in here]
            record[1] = block.add(b"".join(body) + struct.pack("<2hI", END, END, 0))
        if movie in scrolling:
            record[2] = credits(block, movie, widths, short)
        if any(record):
            table[number] = block.add(struct.pack("<3I", *record))
    struct.pack_into(f"<{COUNT}I", block.data, 0, *table)
    return bytes(block.data)


def main() -> int:
    print("card\tunpacked\tpacked")
    for row in movtext.cards():
        print(f"{row['id']}\t{len(unpacked(row['id']))}\t{len(packed(row['id']))}")
    print(f"all movies: {len(layout(0x80100000))} bytes")
    return 0


if __name__ == "__main__":
    main()
