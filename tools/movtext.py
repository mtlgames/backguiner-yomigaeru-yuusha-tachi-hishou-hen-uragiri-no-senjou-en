"""The English for the lettering inside the movies: cards and captions (movies/cards.tsv), credits (movies/credits.tsv).
G26 to G34 in docs/re/graphics.md.

    python -X utf8 tools/movtext.py            -> graphics/en/movies/*.png and previews on the original frames,
                                                  work/gfx/movie_cards.png and credits_MOV073.png (left the original)
    python -X utf8 tools/movtext.py --measure  -> strength of the Japanese by frame, to check `first`, `last`, `in` and `out`

The movies are not re-encoded: the engine is to change the decoded picture before it is shown, as in the prequel. The
opening's cards are the same as in disc 3's repo. Two ways to take the Japanese away:
  strokes  it stands on a picture: only its strokes are filled, each row straight from the pixel left of a stroke to the
           pixel right of it, and the English goes over that
  flat     it stands on black, or on white that turns black: the boxes get the colour of the frame's top left corner

cards.tsv, frames counted from 0 (15 a second), measured on the whole decoded movie:
  first, last  every frame with Japanese lettering on it, however faint
  in, out      frames the lettering takes to fade in and out (1 = at once)
  boxes        where the Japanese is: x0-x1,y0-y1 ..., after "flat" for the second way, after "wide" to fill two pixels
               more around the strokes (they come in blurred)
  layout       per line of `en`: size, x, baseline, l(eft) m(iddle) r(ight), then if not bold and white: title (font) and
               yellow or gold; "logo" = the picture redraw.py draws

Files, 320x240 each:
  MOVnnn_cN.png      grey mask of the English (drawn in its colour over its own mask grown by a pixel, in dark blue); the
                     logo in colour, exactly black = see-through
  MOVnnn_cN_jp.png   the pixels to fill or clear, black and white

credits.tsv: `row` = middle row of the line in the strip of tools/credits.py (run it first, and tools/movies.py); `pair` =
role | name, in two columns. The engine is to draw them as text in the game's own font.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import font  # noqa: E402
import movies  # noqa: E402
import redraw  # noqa: E402

OUT, WORK, MOV = ROOT / "graphics/en/movies", ROOT / "work/gfx", ROOT / "work/mov"
W, H, UP = 320, 240, 4
ANCHOR = {"l": "ls", "m": "ms", "r": "rs"}
EDGE = (16, 16, 40)
WHITE = (255, 255, 255)
INKS = {"yellow": (232, 224, 64), "gold": (248, 208, 32)}
GAP = 16  # between the two columns of the credits
COLOURS = {"yellow": (232, 224, 64), "white": (240, 240, 240), "small": (240, 240, 240), "title": (64, 184, 248),
           "head": (48, 216, 128), "role": (240, 240, 240), "pair": (240, 240, 240)}
CREDITS = "MOV073"


def table(name: str) -> list[dict[str, str]]:
    head, *rows = [r.split("\t") for r in (ROOT / "movies" / name).read_text(encoding="utf-8").splitlines()]
    if bad := [r for r in rows if len(r) != len(head)]:
        raise ValueError(f"{name}: wrong column count in {bad[0]}")
    return [dict(zip(head, r)) for r in rows]


def movie(row: dict[str, str]) -> str:
    return row["id"].split(":")[0]


def cards() -> list[dict[str, str]]:
    """cards.tsv, its frame numbers checked against each other."""
    rows, before = table("cards.tsv"), {}
    for r in rows:
        first, last = int(r["first"]), int(r["last"])
        if not before.get(movie(r), -1) < first < last or int(r["in"]) + int(r["out"]) > last - first:
            raise ValueError(f"{r['id']}: frames out of order")
        if r["layout"] != "logo" and len(r["layout"].split(";")) != len(r["en"].split("[n]")):
            raise ValueError(f"{r['id']}: a place for every line")
        before[movie(r)] = last
    return rows


def path(row: dict[str, str], more: str = "") -> Path:
    return OUT / f"{row['id'].replace(':', '_')}{more}.png"


def picture(row: dict[str, str]) -> Image.Image:
    """The English of a card: a grey mask, or the logo in colour."""
    if row["layout"] == "logo":
        return redraw.logo(row["en"], [(121, (255, 214, 74)), (127, (255, 181, 49)), (134, (222, 90, 16))], (33, 8, 0))
    big = Image.new("L", (W * UP, H * UP))
    for text, place in zip(row["en"].split("[n]"), row["layout"].split(";")):
        size, x, y, side, *look = place.split()
        name = redraw.TITLE if "title" in look else redraw.BOLD
        face = ImageFont.truetype(str(ROOT / "fonts" / name), int(size) * UP)
        box = ImageDraw.Draw(big).textbbox((int(x) * UP, int(y) * UP), text, face, anchor=ANCHOR[side])
        if box[0] < 12 * UP or box[2] > (W - 12) * UP:
            raise ValueError(f"{row['id']}: {text} runs from {box[0] // UP} to {box[2] // UP}")
        ImageDraw.Draw(big).text((int(x) * UP, int(y) * UP), text, 255, face, anchor=ANCHOR[side])
    return big.resize((W, H), Image.LANCZOS)


def ink(row: dict[str, str]) -> tuple[int, int, int]:
    """One colour a card."""
    return next((INKS[w] for w in row["layout"].replace(";", " ").split() if w in INKS), WHITE)


def strength(row: dict[str, str], n: int) -> float:
    first, last = int(row["first"]), int(row["last"])
    return max(0.0, min(1.0, (n - first + 1) / int(row["in"]), (last + 1 - n) / int(row["out"])))


def decode(name: str) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(movies.raw(name)), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout
    return np.frombuffer(raw, "uint8").reshape(-1, H, W, 3)


def flat(row: dict[str, str]) -> bool:
    return row["boxes"].startswith("flat ")


def inside(row: dict[str, str]) -> np.ndarray:
    area = np.zeros((H, W), bool)
    for box in row["boxes"].removeprefix("flat ").removeprefix("wide ").split():
        (x0, x1), (y0, y1) = (map(int, part.split("-")) for part in box.split(","))
        area[y0:y1 + 1, x0:x1 + 1] = True
    return area


def widen(m: np.ndarray) -> np.ndarray:
    return np.asarray(Image.fromarray(m.astype("uint8") * 255).filter(ImageFilter.MaxFilter(3))) > 0


def strokes(row: dict[str, str], film: np.ndarray) -> np.ndarray:
    """What lasts while the card stands at full strength: white for text, any colour for the logo. Flat: the boxes."""
    if flat(row):
        return inside(row)
    stands = film[int(row["first"]) + int(row["in"]):int(row["last"]) + 1 - int(row["out"])]
    if row["layout"] == "logo":
        lasting = stands.astype(float).std(axis=0).max(axis=2) < 16
    else:
        lasting = np.percentile(stands.min(axis=3), 6, axis=0) > 128
    m = widen(lasting & inside(row)) & widen(inside(row))
    return widen(widen(m)) if row["boxes"].startswith("wide ") else m


def filled(row: dict[str, str], frame: np.ndarray, hidden: np.ndarray) -> np.ndarray:
    out, x = frame.astype(float), np.arange(W)
    if flat(row):
        out[hidden] = frame[:4, :4].mean(axis=(0, 1))
        return out
    for y in np.nonzero(hidden.any(axis=1))[0]:
        ok = ~hidden[y]
        for c in range(3):
            out[y, ~ok, c] = np.interp(x[~ok], x[ok], out[y, ok, c])
    return out


def shown(row: dict[str, str], frame: np.ndarray, hidden: np.ndarray, n: int) -> Image.Image:
    """A frame as the game is to show it."""
    k, letters = strength(row, n), picture(row)
    im = Image.fromarray((filled(row, frame, hidden) if k else frame).round().astype("uint8"))
    if row["layout"] == "logo":
        im.paste(letters, mask=Image.fromarray((np.asarray(letters).any(axis=2) * round(255 * k)).astype("uint8")))
        return im
    im.paste(EDGE, mask=letters.filter(ImageFilter.MaxFilter(3)).point(lambda v: round(v * k * 0.7)))
    im.paste(ink(row), mask=letters.point(lambda v: round(v * k)))
    return im


def measure(row: dict[str, str], film: np.ndarray) -> str:
    m, out = strokes(row, film), []
    hidden = widen(m)
    first, last = int(row["first"]), int(row["last"])
    for n in [*range(max(0, first - 4), first + int(row["in"]) + 3), *range(last - int(row["out"]) - 2, min(len(film), last + 5))]:
        behind = filled(row, film[n], hidden)[m].mean(axis=1)
        there, use = film[n][m].mean(axis=1), behind < 150
        out.append(f"{n}:{100 * np.percentile((there[use] - behind[use]) / (240 - behind[use]), 80):.0f}" if use.sum() > 30 else f"{n}:?")
    return f"{row['id']} " + " ".join(out)


def write(im: Image.Image, x: int, y: int, text: str, colour: tuple[int, int, int], glyphs: dict) -> None:
    for c in text:
        advance, rows = glyphs[c]
        for dy, r in enumerate(rows):
            for dx in range(16):
                if r >> 15 - dx & 1:
                    im.putpixel((x + dx, y + dy), colour)
        x += advance


def credits(rows: list[dict[str, str]], height: int) -> Image.Image:
    im, glyphs, last = Image.new("RGB", (W, height)), font.glyphs(), -99

    def length(text: str) -> int:
        return sum(glyphs[c][0] for c in text) - 1

    for r in rows:
        y = int(r["row"])
        if y - last < 13:
            raise ValueError(f"credits row {y}: {y - last} rows under the line before")
        last = y
        if r["style"] == "pair":
            left, right = r["en"].split(" | ")
            if length(left) > W // 2 - GAP or length(right) > W // 2 - GAP:
                raise ValueError(f"credits row {y}: {r['en']} is too wide")
            write(im, W // 2 - GAP // 2 - length(left), y - 6, left, COLOURS["role"], glyphs)
            write(im, W // 2 + GAP // 2, y - 6, right, COLOURS["pair"], glyphs)
        else:
            if length(r["en"]) > W - 16:
                raise ValueError(f"credits row {y}: {r['en']} is too wide")
            write(im, (W - length(r["en"])) // 2, y - 6, r["en"], COLOURS[r["style"]], glyphs)
    return im


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    rows = cards()
    names = sorted({movie(r) for r in rows})
    with ThreadPoolExecutor(3) as pool:
        films = dict(zip(names, pool.map(decode, names)))
    if "--measure" in sys.argv:
        print("\n".join(measure(r, films[movie(r)]) for r in rows))
        return 0
    sheet = Image.new("RGB", (6 * (W + 4), len(rows) * (H + 4)), (0, 90, 0))
    for y, row in enumerate(rows):
        film = films[movie(row)]
        hidden = strokes(row, film)
        picture(row).save(path(row))
        Image.fromarray(hidden).save(path(row, "_jp"))
        first, last = int(row["first"]), int(row["last"])
        step = (last - first) // 4
        for x, n in enumerate((first + step, first + int(row["in"]) // 2, first + step + 1, first + 2 * step, first + 3 * step, last - 6)):
            im = Image.fromarray(film[n]) if x == 0 else shown(row, film[n], hidden, n)
            sheet.paste(im, (x * (W + 4), y * (H + 4)))
    sheet.save(WORK / "movie_cards.png")
    theirs = Image.open(MOV / f"credits_{CREDITS}.png").convert("RGB")
    names = table("credits.tsv")
    pair = Image.new("RGB", (W * 2, theirs.height))
    pair.paste(theirs, (0, 0))
    pair.paste(credits(names, theirs.height), (W, 0))
    pair.save(WORK / f"credits_{CREDITS}.png")
    print(f"{len(rows)} cards, work/gfx/movie_cards.png (first column: the original), {len(names)} credit lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
