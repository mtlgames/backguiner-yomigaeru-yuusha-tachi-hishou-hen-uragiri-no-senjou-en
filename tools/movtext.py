"""The English for the lettering inside the movies: cards and captions (movies/cards.tsv), credits (movies/credits.tsv).
G26 to G34 in docs/re/graphics.md.

    python -X utf8 tools/movtext.py            -> graphics/en/movies/*.png and previews on the original frames,
                                                  work/gfx/movie_cards.png and credits_MOV073.png (left the original)
    python -X utf8 tools/movtext.py --measure  -> strength of the Japanese by frame, to check `first`, `last`, `in` and `out`

The movies are not re-encoded: the engine is to change the decoded picture before it is shown, as in the prequel. The
opening's cards are the same as in disc 3's repo. Two ways to take the Japanese away:
  strokes  it stands on a picture: only its strokes are filled, each column straight from the pixel above a stroke to the
           pixel below it (the player decodes strips of 16 columns), within what white of the card's strength can have
           covered, so `in` and `out` must not be weaker than --measure says; the English goes over that. While the opening's
           large logo is faint, in its fades, it is taken out of the picture instead (behind())
  flat    it stands on black, or on white that turns black: the boxes get the colour of the frame's top left corner

cards.tsv, frames counted from 0 (15 a second), measured on the whole decoded movie:
  first, last  every frame with Japanese lettering on it, however faint
  in, out      frames the lettering takes to fade in and out (1 = at once)
  boxes        where the Japanese is: x0-x1,y0-y1 ..., after "flat" for the second way, after "wide" to fill two pixels
               more around the strokes (they come in blurred)
  layout       per line of `en`: size, x, baseline, l(eft) m(iddle) r(ight), then if not bold and white: title (font) and
               yellow or gold; "logo" = the picture redraw.py draws

Files, 320x240 each:
  MOVnnn_cN.png      grey mask of the English (drawn in its colour over its own mask grown by a pixel, in dark blue); the
                     logo in colour with an alpha channel
  MOVnnn_cN_jp.png   the pixels to fill or clear, black and white

credits.tsv: `row` = middle row of the line in the strip of tools/credits.py (run it first, and tools/movies.py); `pair` =
role | name, in two columns. The engine is to draw them as text in the game's own font.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from functools import cache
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
EDGE, EDGE_SHARE = (16, 16, 40), 0.7
WHITE = (255, 255, 255)
INKS = {"yellow": (232, 224, 64), "gold": (248, 208, 32)}
GAP = 16  # between the two columns of the credits
COLOURS = {"yellow": (232, 224, 64), "white": (240, 240, 240), "small": (240, 240, 240), "title": (64, 184, 248),
           "head": (48, 216, 128), "role": (240, 240, 240), "pair": (240, 240, 240)}
CREDITS = "MOV073"
STILL = ("MOV036:c3", "MOV036:c11")  # cards over a shot that hardly moves
SPARE = 12  # levels by which the movie's compression may be off: behind(), and in movies.asm
LOGO = 0.12, 0.5  # strengths of the Japanese logo between which the English one fades in: english(), behind()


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
        # Drawn on black and on white: how much of the ground shows through is the alpha
        look = [(121, (255, 214, 74)), (127, (255, 181, 49)), (134, (222, 90, 16))], (33, 8, 0)
        black, white = (np.asarray(redraw.logo(row["en"], *look, back)).astype(int) for back in (0, 255))
        alpha = (255 - (white - black).max(axis=2)).clip(0, 255)
        colour = (black * 255 / np.maximum(alpha, 1)[..., None]).round().clip(0, 255) * (alpha > 0)[..., None]
        return Image.fromarray(np.dstack([colour, alpha]).astype("uint8"), "RGBA")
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


def english(row: dict[str, str], n: int) -> float:
    """Strength of the English in a frame: the Japanese's, but the logo's goes from nothing to solid between LOGO[0] and
    LOGO[1]. A console can't take the one logo out and blend the other in within a frame's time for the whole fade."""
    k = strength(row, n)
    return min(1.0, max(0.0, (k - LOGO[0]) / (LOGO[1] - LOGO[0]))) if row["layout"] == "logo" else k


def decode(name: str, frames: int | None = None) -> np.ndarray:
    """All frames of a movie, or its first ones."""
    most = ["-frames:v", str(frames)] if frames else []
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(movies.raw(name)), *most, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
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


@cache
def outline() -> np.ndarray:
    """The pixels of the title still WALL1 95, which the opening's logo stands on."""
    return np.asarray(redraw.original("DATA/WALL1", 95)).any(axis=2)


def standing(row: dict[str, str], film: np.ndarray) -> np.ndarray:
    """The frames with the card at full strength."""
    return film[int(row["first"]) + int(row["in"]):int(row["last"]) + 1 - int(row["out"])]


def strokes(row: dict[str, str], film: np.ndarray) -> np.ndarray:
    """The lettering and the pixels around it, which the movie's compression has mixed with it. Flat: the boxes.

    The logo is the title picture WALL1 95, pixel on pixel. Text is what stays bright while the card stands at full
    strength. In a STILL shot skin and hair stay bright too, but not white: there it must also touch a nearly white pixel."""
    if flat(row):
        return inside(row)
    if row["layout"] == "logo":
        return widen(widen(outline()))
    least = np.percentile(standing(row, film).min(axis=3), 6, axis=0) * inside(row)
    if row["id"] in STILL:
        lasting = (least > 128) & widen(least > 170)
    else:
        lasting = least > (100 if movie(row) == "MOV036" else 128)
    m = widen(lasting) & widen(inside(row))
    return widen(widen(m)) if row["boxes"].startswith("wide ") else m


def left(row: dict[str, str], film: np.ndarray, hidden: np.ndarray) -> int:
    """Pixels of the logo card outside the English that stay orange once `hidden` is filled: the lower lines of the Japanese
    are orange, the picture behind them only for moments. (The staff's white can't be told from a white drawing this way.)"""
    seen = [filled(row, frame, hidden) for frame in standing(row, film)[::5]]
    orange = np.mean([(a[..., 0] - a[..., 2] > 60) & (a[..., 0] > 120) for a in seen], axis=0) > 0.7
    return int((orange & (np.asarray(picture(row))[..., 3] == 0)).sum())


def filled(row: dict[str, str], frame: np.ndarray, hidden: np.ndarray) -> np.ndarray:
    out, y = frame.astype(float), np.arange(H)
    if flat(row):
        out[hidden] = frame[:4, :4].mean(axis=(0, 1))
        return out
    for x in np.nonzero(hidden.any(axis=0))[0]:
        ok = ~hidden[:, x]
        for c in range(3):
            out[~ok, x, c] = np.interp(y[~ok], y[ok], out[ok, x, c])
    return out


def look(row: dict[str, str], film: np.ndarray) -> np.ndarray | None:
    """The Japanese logo as the movie shows it: its mean over the frames at full strength; None for the other cards. (The
    still WALL1 95 has other levels and sharper colour edges: taken out of a frame, it leaves coloured outlines.)"""
    return standing(row, film).mean(axis=0) if row["layout"] == "logo" else None


def behind(row: dict[str, str], frame: np.ndarray, hidden: np.ndarray, n: int, logo: np.ndarray | None) -> np.ndarray:
    """A frame without the Japanese, before the English goes on. `logo` is look().

    Text is filled, but only as far as white of that strength can have changed a pixel (and SPARE levels): never brighter
    than it is, never darker than it was if all of the white is taken out. So a faint card leaves the picture whole.
    The logo is too large to fill while the English is too faint to cover it: below a strength of LOGO[1] it is taken out
    of the mixture instead; from there on the English is solid, and what it leaves is filled."""
    k = strength(row, n)
    if not k:
        return frame.astype(float)
    if logo is None and not flat(row):
        seen = frame.astype(float)
        least = (seen - 255 * k) / (1 - k) if k < 1 else np.zeros_like(seen)
        return np.where(hidden[..., None], filled(row, frame, hidden).clip(least - SPARE, seen + SPARE), seen).clip(0, 255)
    if logo is None or k >= LOGO[1]:
        return filled(row, frame, hidden)
    out, on = frame.astype(float), outline()
    out[on] = ((out[on] - k * logo[on]) / (1 - k)).clip(0, 255)
    return out


def print_left(back: np.ndarray, logo: np.ndarray) -> float:
    """How strongly the Japanese logo still stands in a picture, 1 = fully: its edges fitted to the picture's edges."""
    on = outline()
    across, down = on[:, 1:] & on[:, :-1], on[1:] & on[:-1]
    a, b = (np.concatenate([np.diff(p, axis=1)[across].ravel(), np.diff(p, axis=0)[down].ravel()]) for p in (logo, back))
    return float((a * b).sum() / (a * a).sum())


def fades(row: dict[str, str], film: np.ndarray, hidden: np.ndarray) -> list[tuple[int, float, int]]:
    """Every frame of the logo's fades: (frame, Japanese left as print_left() has it, pixels changed by more than taking a
    logo of that strength out can change them, plus 40 levels: the picture is torn there). Pixels under solid English don't count."""
    logo, out, solid = look(row, film), [], np.asarray(picture(row).getchannel("A")) == 255
    first, last = int(row["first"]), int(row["last"])
    for n in [*range(first, first + int(row["in"])), *range(last + 1 - int(row["out"]), last + 1)]:
        k, back = strength(row, n), behind(row, film[n], hidden, n, logo)
        moved = np.abs(back - film[n]).max(axis=2) - 40
        seen = ~solid if english(row, n) == 1 else np.ones_like(solid)
        out.append((n, print_left(back, logo), int((moved > 255 * k)[seen].sum())))
    return out


def shown(row: dict[str, str], frame: np.ndarray, hidden: np.ndarray, n: int, logo: np.ndarray | None) -> Image.Image:
    """A frame as the game is to show it. `logo` is look()."""
    k, letters = english(row, n), picture(row)
    im = Image.fromarray(behind(row, frame, hidden, n, logo).round().astype("uint8"))
    if row["layout"] == "logo":
        im.paste(letters.convert("RGB"), mask=letters.getchannel("A").point(lambda v: round(v * k)))
        return im
    im.paste(EDGE, mask=letters.filter(ImageFilter.MaxFilter(3)).point(lambda v: round(v * k * EDGE_SHARE)))
    im.paste(ink(row), mask=letters.point(lambda v: round(v * k)))
    return im


def measure(row: dict[str, str], film: np.ndarray) -> str:
    m, out = strokes(row, film), []
    hidden, logo = widen(m), look(row, film)
    first, last = int(row["first"]), int(row["last"])
    for n in [*range(max(0, first - 4), first + int(row["in"]) + 3), *range(last - int(row["out"]) - 2, min(len(film), last + 5))]:
        if logo is not None:  # measured / as strength() has it
            out.append(f"{n}:{100 * print_left(film[n].astype(float), logo):.0f}/{100 * strength(row, n):.0f}")
            continue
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
        step, logo = (last - first) // 4, look(row, film)
        for x, n in enumerate((first + step, first + int(row["in"]) // 2, first + step + 1, first + 2 * step, first + 3 * step, last - 6)):
            im = Image.fromarray(film[n]) if x == 0 else shown(row, film[n], hidden, n, logo)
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
