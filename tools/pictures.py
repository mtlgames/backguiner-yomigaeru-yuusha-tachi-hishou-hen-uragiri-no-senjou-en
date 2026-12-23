"""Puts the redrawn pictures (tools/redraw.py) into WALL1, WALL2 and WALL3.BPE; build.py calls files().

They are 320x240 TIMs with 256 colours of their own. Colour 0 of the cards and logos is 0000, see-through; no other colour
may be 0000. The publisher card and the upgrade screen are the disc's own pictures: only the pixels the redraw changes get
a new colour number, from the palette that is there.
"""
import struct
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

from PIL import Image, ImageChops

import bpe
import disc
import gfx
import redraw

HEAD, CLUT, PIXELS, SIZE = 20, 0x200, 20 + 0x200 + 12, 77344  # TIM: header and CLUT block head, colours, image block head
CARDS = {"WALL1": (89, 94, 95), "WALL2": tuple(range(29))}
FAINT = 20  # the shadows are 40 to 48 at their brightest channel


def colour(rgb: tuple[int, int, int]) -> int:
    r, g, b = (v * 31 // 255 for v in rgb)
    return r | g << 5 | b << 10


def check(tim: bytes) -> None:
    blocks = struct.unpack_from("<2I", tim, 0), struct.unpack_from("<I4H", tim, 8), struct.unpack_from("<I4H", tim, HEAD + CLUT)
    if len(tim) != SIZE or blocks != ((0x10, 9), (CLUT + 12, 0, 480, 256, 1), (redraw.W * redraw.H + 12, 0, 0, redraw.W // 2, redraw.H)):
        raise ValueError(f"not the expected picture: {blocks}")


def lettering(tim: bytes, im: Image.Image) -> bytes:
    """The TIM with `im` for its picture: at most 255 colours, and black = see-through. So is anything darker than half a
    shadow: the faint outer edge of the letters would be solid black dots on the picture behind them."""
    check(tim)
    im = im.convert("RGB")
    im.paste((0, 0, 0), mask=ImageChops.lighter(ImageChops.lighter(*im.split()[:2]), im.split()[2]).point(lambda v: 255 * (v < FAINT)))
    flat = im.quantize(255, Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    table = flat.getpalette()
    used = max(flat.getextrema()) + 1
    colours = [colour(tuple(table[3 * n:3 * n + 3])) or 0x0421 for n in range(used)]
    raw = im.tobytes()
    pixels = bytes(n + 1 if any(raw[3 * at:3 * at + 3]) else 0 for at, n in enumerate(flat.tobytes()))
    return tim[:HEAD] + struct.pack("<256H", 0, *colours, *[0] * (255 - used)) + tim[HEAD + CLUT:PIXELS] + pixels


def patched(tim: bytes, im: Image.Image) -> bytes:
    """The TIM with the pixels where `im` differs from its picture set to the nearest of its own colours."""
    check(tim)
    palette = gfx.palette(tim[HEAD:HEAD + CLUT])
    pixels = bytearray(tim[PIXELS:])

    @lru_cache(None)
    def nearest(rgb):
        return min(range(256), key=lambda n: sum((a - b) ** 2 for a, b in zip(rgb, palette[n])))

    raw = im.convert("RGB").tobytes()
    for at in range(len(pixels)):
        rgb = tuple(raw[3 * at:3 * at + 3])
        if rgb != palette[pixels[at]]:
            pixels[at] = nearest(rgb)
    return tim[:PIXELS] + bytes(pixels)


def packed(name: str, number: int, old: bytes) -> bytes:
    if name == "WALL3":
        return bpe.compress(patched(bpe.decompress(old), redraw.COMPOSED[f"{name}_{number}"]()))
    return bpe.compress(lettering(bpe.decompress(old), Image.open(redraw.OUT / f"{name}_{number}.png")))


def files() -> dict[str, bytes]:
    archives, out = {}, {}
    for number in range(4):
        data = (disc.tree(1) / f"DATA/WALL{number}.BPE").read_bytes()
        archives[f"WALL{number}"] = [data[o:o + s] for o, s in bpe.entries(data)]
    most = max(len(raw) for items in archives.values() for raw in items)  # one routine (8001F804) loads all four
    todo = CARDS | {"WALL3": tuple(int(name.split("_")[1]) for name in redraw.COMPOSED)}
    with ProcessPoolExecutor(4) as pool:
        jobs = {(name, n): pool.submit(packed, name, n, archives[name][n]) for name, numbers in todo.items() for n in numbers}
        for (name, n), job in jobs.items():
            archives[name][n] = new = job.result()
            if len(new) > most:
                raise ValueError(f"{name} {n}: {len(new)} bytes packed, more than any entry of the four archives ({most})")
    for name in todo:
        out[f"DATA/{name}.BPE"] = bpe.pack(archives[name], 0x800)
    return out
