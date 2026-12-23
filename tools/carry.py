"""Takes the English of the prequel over for every row of script/ whose Japanese it has word for word.

    python -X utf8 tools/carry.py [PREQUEL] [--write]     default: ../backguiner-...-kakusei-hen-guiner-tensei-en

Only empty `en` cells are filled. Where the prequel has several versions of a text, the one with the same id, neighbours,
speaker and window wins; a tie is listed (AMBIGUOUS) and the first is taken. Without --write it only lists.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREQUEL = ROOT.parent / "backguiner-yomigaeru-yuusha-tachi-kakusei-hen-guiner-tensei-en"


def read(path: Path) -> list[list[str]]:
    rows = [r.split("\t") for r in path.read_text(encoding="utf-8").rstrip("\n").split("\n")]
    if bad := [r for r in rows if len(r) != 5]:
        raise ValueError(f"{path}: not five columns: {bad[0]}")
    return rows


def load(base: Path) -> dict[Path, list[list[str]]]:
    return {p.relative_to(base): read(p) for p in sorted((base / "script").rglob("*.tsv"))}


def near(rows: list[list[str]], n: int) -> list[str]:
    return [rows[k][4] if 0 < k < len(rows) else "" for k in (n - 2, n - 1, n + 1, n + 2)]


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--write"]
    known: dict[str, list] = {}
    for path, rows in load(Path(args[0]) if args else PREQUEL).items():
        for n, (eid, box, speaker, en, jp) in enumerate(rows[1:], 1):
            if en:
                known.setdefault(jp, []).append((path, eid, box, speaker, near(rows, n), en))
    filled = total = 0
    for path, rows in load(ROOT).items():
        changed = 0
        for n, row in enumerate(rows[1:], 1):
            eid, box, speaker, en, jp = row
            total += 1
            if en or jp not in known:
                continue
            here = near(rows, n)

            def score(k):
                return (4 * (k[1] == eid) + 3 * (k[3] == speaker) + 3 * (k[2] == box) + 2 * (k[0] == path)
                        + 2 * sum(a == b != "" for a, b in zip(k[4], here)))
            best = max(map(score, known[jp]))
            versions = {k[5] for k in known[jp] if score(k) == best}
            row[3] = next(k[5] for k in known[jp] if score(k) == best)
            if len(versions) > 1:
                print(f"AMBIGUOUS {eid} | {speaker} | {jp} | {sorted(versions)}")
            changed += 1
        filled += changed
        if changed and "--write" in sys.argv:
            (ROOT / path).write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8", newline="\n")
    print(f"{filled} of {total} rows {'filled' if '--write' in sys.argv else 'can be filled'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
