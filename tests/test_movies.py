"""Subtitles, cards and credits in the movies: the built executable's own code, in an emulated CPU, draws what the tables say."""
import struct
import sys
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
sys.path += [str(ROOT / "tools"), str(ROOT / "tools/debug"), str(ROOT / "tests")]

import disc  # noqa: E402
import engine  # noqa: E402
import extract  # noqa: E402
import font  # noqa: E402
import moviedata  # noqa: E402
import movshow  # noqa: E402
import movtext  # noqa: E402

try:
    import unicorn
except ImportError:
    unicorn = None

HAVE = disc.cue(1) and disc.cue(2)
W, H = 320, 240
TALL = 12  # movies.asm


def backdrop() -> Image.Image:
    """A picture whose every column and row differs."""
    return Image.merge("RGB", [Image.linear_gradient("L").rotate(turn).resize((W, H)) for turn in (0, 90, 180)])


def apart(a: Image.Image, b: Image.Image) -> int:
    return max(high for _low, high in ImageChops.difference(a, b).getextrema())


def scroll(number: int) -> int | None:
    """Strip row at the top of the screen, straight lines between the points of scroll.tsv."""
    at = [(int(r["frame"]), int(r["row"])) for r in movtext.table("scroll.tsv")]
    if not at[0][0] <= number < at[-1][0]:
        return None
    n = max(i for i, p in enumerate(at) if p[0] <= number)
    (a, row), (b, end) = at[n], at[n + 1]
    return int(np.floor(row + (end - row) * (number - a) / (b - a) + 1e-9))


@unittest.skipUnless(HAVE and unicorn, "needs the dumps in rom/ and the unicorn package")
class MovieTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exe = engine.build(extract.exe_bytes(), {}, engine.Strings())
        cls.glyphs, cls.back = font.glyphs(), backdrop()
        cls.subs = movtext.table("subs.tsv")

    def setUp(self):
        self.player = movshow.Player(self.exe)

    def lines(self, movie):
        return moviedata.spans([r for r in self.subs if r["id"].startswith(movie + ":")])

    def test_movies_without_text_stay_as_they_are(self):
        for movie in ("MOV033", "MOV043", "MOV072", "MOV099"):  # 099: over the table's end
            self.player.start(movie)
            self.assertEqual(apart(self.player.frame(self.back, 100)[0], self.back), 0, movie)

    def test_nothing_is_drawn_after_a_movie(self):
        first, _last, _text = self.lines("MOV037")[0]
        self.player.start("MOV037")
        self.assertGreater(apart(self.player.frame(self.back, first)[0], self.back), 0)
        self.player.stop()
        self.assertEqual(apart(self.player.frame(self.back, first)[0], self.back), 0)

    def subtitled(self, text):
        im, lines, ink = self.back.copy(), text.split("[n]"), Image.new("L", (W, H))
        bold = {c: (advance + 1, [r | r >> 1 for r in rows]) for c, (advance, rows) in self.glyphs.items()}
        for y, line in zip((210,) if len(lines) == 1 else (196, 210), lines):
            movtext.write(ink, (W - (sum(bold[c][0] for c in line) - 1)) // 2, y + 1, line, 255, bold)
        edge = Image.new("L", (W, H))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                edge = ImageChops.lighter(edge, ImageChops.offset(ink, dx, dy))
        im.paste((0, 0, 0), mask=edge)
        im.paste((240, 240, 240), mask=ink)
        return im

    def test_subtitles(self):
        """Every subtitle in its middle; the first ones of three movies also at the frames where they start and end."""
        self.assertEqual(sum(len(self.lines(m)) for m in {r["id"][:6] for r in self.subs}), len(self.subs))
        cards = [(r["id"][:6], int(r["first"]), int(r["last"])) for r in movtext.cards()]
        for movie in sorted({r["id"][:6] for r in self.subs}):
            self.player.start(movie)
            lines = self.lines(movie)
            shown = {n: text for a, b, text in lines for n in range(a, b + 1)}
            frames = {(a + b) // 2 for a, b, _t in lines}
            if movie in ("MOV037", "MOV054", "MOV071"):
                frames |= {n for a, b, _t in lines[:3] + lines[-1:] for n in (a - 1, a, b, b + 1)}
            for n in sorted(frames):
                with self.subTest(movie=movie, frame=n):
                    got, want = self.player.frame(self.back, n)[0], self.subtitled(shown[n]) if n in shown else self.back
                    card = any(m == movie and a <= n <= b for m, a, b in cards)
                    if card:  # test_cards has the rest of the picture; the fill of one reaches in here, rounded
                        got, want = (im.crop((0, 209, W, H)) for im in (got, want))
                    self.assertLessEqual(apart(got, want), int(card))

    def test_cards(self):
        """Real frames, as movtext.shown() has them: no Japanese, the English at its strength."""
        for movie in sorted({movtext.movie(r) for r in movtext.cards()}):
            self.player.start(movie)
            rows = [r for r in movtext.cards() if movtext.movie(r) == movie]
            want = {}
            for r in rows:
                first, last, rise, fall = (int(r[k]) for k in ("first", "last", "in", "out"))
                for n in {first, first + rise // 3, first + 2 * rise // 3, (first + last) // 2, last - fall // 2, last}:
                    want[n] = r
            film = movshow.frames(movie, list(want))
            subtitles = {n for a, b, _t in self.lines(movie) for n in range(a, b + 1)}
            for n in sorted(want):
                row = want[n]
                hidden = np.asarray(Image.open(movtext.path(row, "_jp")).convert("L")) > 0
                logo = movtext.look(row, movtext.decode(movie, int(row["last"]) + 1)) if row["layout"] == "logo" else None
                right = movtext.shown(row, np.asarray(film[n]), hidden, n, logo)
                self.player.before(n)
                got = self.player.frame(film[n], n)[0]
                if n in subtitles:
                    got, right = got.crop((0, 0, W, 196)), right.crop((0, 0, W, 196))
                off = np.abs(np.asarray(got).astype(int) - np.asarray(right).astype(int)).max(axis=2)
                with self.subTest(card=row["id"], frame=n):
                    # 8 steps of strength for 256; the logo also has 24 colours, and the one it hides 32. Measured: 23 at
                    # most, the logo 66 and 24 pixels over 40; with the wrong table, 200 and 500 pixels
                    self.assertLessEqual(int(off.max()), 75 if logo is not None else 26)
                    self.assertLessEqual(int((off > 40).sum()), 50)
                    self.assertLessEqual(float(off[off > 0].mean()) if off.any() else 0, 9)

    def test_credits(self):
        """While the title comes in, the picture stays above it; from strip row 0 on, nothing of the frame is left."""
        self.player.start(movtext.CREDITS)
        strip = movtext.credits(movtext.table("credits.tsv"), 7533 + 2 * H)
        top = int(movtext.table("credits.tsv")[0]["row"]) - TALL
        for n in (233, 234, 240, 247, 248, 300, 700, 1500, 2000, 3040, 3346, 3347):
            with self.subTest(frame=n):
                now, got = scroll(n), self.player.frame(self.back, n)[0]
                self.assertEqual(now is None, n in (233, 3347))
                if now is None:
                    self.assertEqual(apart(got, self.back), 0)
                    continue
                near = []
                for row in (now, now - 1, now + 1):  # the engine's 8.8 speed may be a row off at the end of a long stretch
                    want = strip.crop((0, row, W, row + H))
                    if now < 0:
                        want.paste(self.back.crop((0, 0, W, top - row)), (0, 0))
                    near.append(apart(got, want))
                self.assertLessEqual(min(near), 4)

    def test_cards_unpack(self):
        for row in movtext.cards():
            self.assertEqual(moviedata.unpack(moviedata.packed(row["id"])), moviedata.unpacked(row["id"]), row["id"])

    def test_scratch_memory_keeps_its_bounds(self):
        """The opening has the largest card, MOV075 cards and subtitles, MOV073 the credits: nothing beside the scratch changes."""
        at = movshow.scratch(self.exe)
        for movie, frames in (("MOV036", (230, 1330)), ("MOV075", (70, 1740)), ("MOV073", (1500, 3600))):
            for a in (at - 0x100, at + engine.SCRATCH_SIZE):
                self.player.m.write(a, b"\xA5" * 0x100)
            self.player.start(movie)
            for n in frames:
                self.player.before(n)
                self.player.frame(self.back, n)
            for a in (at - 0x100, at + engine.SCRATCH_SIZE):
                self.assertEqual(self.player.m.read(a, 0x100), b"\xA5" * 0x100, movie)

    def test_other_memory_means_no_text(self):
        """Should the player's buffers ever lie elsewhere, the engine must keep its hands off."""
        self.player.start("MOV037")
        self.player.m.write(movshow.BUFFERS, struct.pack("<I", movshow.scratch(self.exe) - 0x35A00 - 0x10000))
        first, last, _text = self.lines("MOV037")[0]
        self.assertEqual(apart(self.player.frame(self.back, (first + last) // 2)[0], self.back), 0)

    def test_hooks_replace_whole_instructions(self):
        """The words the hooks overwrite are the ones the notes name (test_build.py: nothing jumps into a hook)."""
        old = extract.exe_bytes()
        word = lambda exe, a: struct.unpack_from("<I", exe, a - engine.FILE_BASE)[0]  # noqa: E731
        for name, a in movshow.CALLS.items():
            self.assertEqual(word(self.exe, a) >> 26, 2 if name == "strip" else 3, name)
            if name != "strip":
                self.assertEqual(word(old, a) >> 26, 3, name)
        self.assertEqual([word(old, a) for a in (0x80030064, 0x80030068)], [0x2446F5C0, 0x88C2002F])


if __name__ == "__main__":
    unittest.main()
