"""Phase 6 check: the whole script passes batches.py lint, every story chapter has a current verdict, the redraws exist.

    python -X utf8 tools/phase6.py      exit 0 only if all three hold; fast subtitles are only a warning

The chapters are cut again from script/ and docs/synopsis.md first, so a verdict on older text no longer counts.
"""
import hashlib
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import movies  # noqa: E402
import movtext  # noqa: E402
import redraw  # noqa: E402
from skill import SKILL  # noqa: E402

STORY = "work/qa/story"
SURVEY = ROOT / "docs/re/graphics.md"
WORDLESS = {f"MOV{n:03d}" for n in (33, 34, 36, 43, 46, 55, 56, 57, 65, 72, 73)} | {"BTL"}  # cries, silence, songs (D16), battle animations


def run(*args: str) -> bool:
    print("$", " ".join(Path(a).name if a.endswith(".py") else a for a in args), flush=True)
    return subprocess.run([sys.executable, "-X", "utf8", *args], cwd=ROOT, stdin=subprocess.DEVNULL).returncode == 0


def stale() -> list[str]:
    """Chapters whose text differs from the one in the manifest."""
    rows = [r.split("\t") for r in (ROOT / STORY / "manifest.tsv").read_text(encoding="utf-8").splitlines() if r]
    known = {Path(r[1]).name: r[2] for r in rows if len(r) > 2}
    return [p.name for p in sorted((ROOT / STORY / "chapters").glob("*.txt"))
            if known.get(p.name) != hashlib.sha1(p.read_bytes()).hexdigest()]


def survey() -> list[str]:
    """Rows of the graphics survey that name neither a redraw nor the reason to keep the Japanese (last column)."""
    rows = [r for r in SURVEY.read_text(encoding="utf-8").splitlines() if re.match(r"\| G\d", r)]
    return [r.split("|")[1].strip() for r in rows if not re.search(r"\| (drawn|composed|kept): [^|]+\|$", r)] if rows else ["survey"]


def pictures() -> list[str]:
    """Redraws that are missing, older than tools/redraw.py or no different from the disc's picture."""
    bad = [name for name, im in redraw.drawn().items()
           if not (p := redraw.OUT / f"{name}.png").exists() or Image.open(p).tobytes() != im.tobytes()]
    for name, draw in redraw.COMPOSED.items():
        archive, _, entry = name.rpartition("_")
        if draw().tobytes() == redraw.original("DATA/" + archive, int(entry)).tobytes():
            bad.append(name)
    return bad


def cards() -> list[str]:
    """Movie cards whose lettering or strokes to fill are missing or older than movies/cards.tsv and tools/movtext.py (cards()
    checks the frame numbers), and the logo card if Japanese shows past the strokes and the English, or if a frame of its
    fades still has the Japanese or a torn picture (filling there tears thousands of pixels)."""
    by_movie = {}
    for r in movtext.cards():
        by_movie.setdefault(movtext.movie(r), []).append(r)
    with ThreadPoolExecutor(3) as pool:  # not more: a decoded movie takes up to 1 GB
        return sum(pool.map(cards_of, by_movie, by_movie.values()), [])


def cards_of(name: str, rows: list[dict[str, str]]) -> list[str]:
    bad, film = [], movtext.decode(name)
    for r in rows:
        ink, jp = movtext.path(r), movtext.path(r, "_jp")
        if not ink.exists() or not jp.exists() or Image.open(ink).tobytes() != movtext.picture(r).tobytes():
            bad.append(r["id"])
            continue
        hidden = np.asarray(Image.open(jp).convert("L")) > 0
        if (hidden != movtext.strokes(r, film)).any():
            bad.append(f"{r['id']} (_jp)")
        if r["layout"] != "logo":
            continue
        if n := movtext.left(r, film, hidden):
            bad.append(f"{r['id']} ({n} pixels of the Japanese left)")
        if frames := [str(n) for n, japanese, torn in movtext.fades(r, film, hidden) if abs(japanese) > 0.06 or torn > 100]:
            bad.append(f"{r['id']} (picture torn or Japanese left in the fades: frames {' '.join(frames)})")
    return bad


def speech() -> tuple[list[str], list[str]]:
    """(movies with words but no subtitle, subtitles out of order or under 1 s; subtitles over 17 characters a second)."""
    bad, quick, last = [], [], {}
    for r in movtext.table("subs.tsv"):
        name, start, end = movtext.movie(r), float(r["start"]), float(r["end"])
        if start < last.get(name, 0) or round(end - start, 1) < 1:
            bad.append(r["id"])
        if len(r["en"].replace("[n]", " ")) / (end - start) > 17:
            quick.append(r["id"])
        last[name] = end
    return bad + sorted(set(movies.sources()) - WORDLESS - set(last)), quick


def main() -> int:
    silent, quick = speech()
    if quick:
        print(f"warning: {len(quick)} subtitles are fast: {', '.join(quick)}")
    ok = run("tools/batches.py", "lint") & run("tools/batches.py", "chapters")
    ok &= run(str(Path(SKILL) / "scripts/qa_gate.py"), "check", f"{STORY}/manifest.tsv", f"{STORY}/verdicts")
    for what, names in (("survey rows without a redraw", survey()), ("graphics missing or old", pictures() + cards()),
                        ("subtitles missing or out of order", silent), ("chapters changed since their verdict", stale())):
        if names:
            ok = False
            print(f"{what}: {', '.join(names)}")
    print("phase 6 ok" if ok else "phase 6 NOT ok")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
