"""Story pass over the chapters whose current text has no "ok" yet:one independent reviewer each, all at once.

    python -X utf8 tools/storypass.py [claude:claude-opus-5-6:high]

Cuts the chapters anew, updates the manifest, sends brief, synopsis, voices, glossary and chapter to the review agent, writes
work/qa/story/reports/<chapter>.md and verdicts/<chapter>.tsv. Exit 1 if a chapter has no ok; Minors stay in the reports.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

STORY = ROOT / "work/qa/story"
GATE, AGENT = (str(Path(SKILL) / "scripts" / name) for name in ("qa_gate.py", "review_agent.py"))
PAPERS = ("docs/story-reviewer-brief.md", "docs/synopsis.md", "docs/style-reference.md", "docs/polish.md", "glossary.md")


def run(*args: str, **more) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-X", "utf8", *args], cwd=ROOT, encoding="utf-8", **more)


def review(chapter: Path, spec: str) -> bool:
    parts = ["Everything you need is below; open no other file. End with the report the brief asks for. Under a heading with no "
             "finding write only the word None: a script counts any other line there as a finding."]
    parts += [f"===== {name}\n{(ROOT / name).read_text(encoding='utf-8')}" for name in PAPERS]
    parts.append(f"===== the chapter, {chapter.name}\n{chapter.read_text(encoding='utf-8')}")
    report = STORY / "reports" / f"{chapter.stem}.md"
    done = run(AGENT, spec, "--out", str(report), input="\n\n".join(parts), capture_output=True)
    if done.returncode:
        print(f"{chapter.stem}: no review\n{done.stdout[-500:]}{done.stderr[-500:]}")
        return False
    verdict = STORY / "verdicts" / f"{chapter.stem}.tsv"
    run(GATE, "verdict", str(report), str(verdict), stdin=subprocess.DEVNULL)
    line = verdict.read_text(encoding="utf-8").strip()
    print(line, flush=True)
    return passed(chapter.stem)


def passed(name: str) -> bool:
    verdict = STORY / "verdicts" / f"{name}.tsv"
    return verdict.exists() and verdict.read_text(encoding="utf-8").split("\t")[1] in ("ok", "fixed")


def main() -> int:
    spec = sys.argv[1] if len(sys.argv) > 1 else "claude:claude-opus-5-6:high"
    manifest = STORY / "manifest.tsv"
    if run("tools/batches.py", "chapters", stdin=subprocess.DEVNULL).returncode:
        return 1
    before = {r.split("\t")[0]: r.split("\t")[2] for r in manifest.read_text(encoding="utf-8").splitlines() if r}
    run(GATE, "init", str(manifest), str(STORY / "chapters"), "--glob", "*.txt", stdin=subprocess.DEVNULL)
    now = {r.split("\t")[0]: r.split("\t")[2] for r in manifest.read_text(encoding="utf-8").splitlines() if r}
    todo = run(GATE, "todo", str(manifest), str(STORY / "verdicts"), stdin=subprocess.DEVNULL, capture_output=True).stdout
    names = [name for name in now if name in todo or before.get(name) != now[name] or not passed(name)]
    print(f"{len(names)} chapters to read: {', '.join(names)}", flush=True)
    with ThreadPoolExecutor(5) as pool:
        good = list(pool.map(lambda name: review(STORY / "chapters" / f"{name}.txt", spec), names))
    return 0 if all(good) else 1


if __name__ == "__main__":
    sys.exit(main())
