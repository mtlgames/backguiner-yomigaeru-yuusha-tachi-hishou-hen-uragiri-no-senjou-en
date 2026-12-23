"""The engine's code keeps the rules of the console's CPU (R3000), which the emulated one of the other tests does not check:
a loaded register can't be read by the next instruction, and no multiplication or division may start within two instructions
after mflo or mfhi."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path += [str(ROOT / "tools")]

import disc  # noqa: E402
import engine  # noqa: E402
import extract  # noqa: E402

HAVE = disc.cue(1) and disc.cue(2)
BRANCHES, JUMPS = (1, 4, 5, 6, 7), (2, 3)


def reads(w: int) -> set[int]:
    op, rs, rt, low = w >> 26, w >> 21 & 31, w >> 16 & 31, w & 63
    if op == 0:
        found = {rt} if low in (0, 2, 3) else {rs} if low in (8, 9, 0x11, 0x13) else set() if low in (0x10, 0x12, 0x0C, 0x0D) else {rs, rt}
    elif op in (2, 3, 0x0F):
        found = set()
    elif op in (4, 5) or 0x28 <= op <= 0x2E:
        found = {rs, rt}
    elif op in (0x10, 0x12):  # mtc0, mtc2, ctc2
        found = {rt} if rs in (4, 6) else set()
    else:  # lwl and lwr also read rt, but the CPU passes them the loaded value
        found = {rs}
    return found - {0}


def loaded(w: int) -> int:
    """The register an instruction loads, 0 = none."""
    op = w >> 26
    return w >> 16 & 31 if 0x20 <= op <= 0x26 or op in (0x10, 0x12) and w >> 21 & 31 in (0, 2) else 0


def target(a: int, w: int) -> int | None:
    if w >> 26 in BRANCHES:
        return a + 4 + 4 * ((w & 0xFFFF ^ 0x8000) - 0x8000)
    return 0x80000000 | (w & 0x3FFFFFF) << 2 if w >> 26 in JUMPS else None


def broken(word, area) -> list[str]:
    """`word(address)` gives an instruction; `area`: the addresses to look at."""
    out = []
    for a in area:
        w, before = word(a), word(a - 4)
        after = {a + 4}
        if (goal := target(a - 4, before)) is not None:  # `a` is a delay slot
            always = before >> 26 in JUMPS or before >> 26 == 4 and before >> 16 & 0x3FF == 0
            after = {goal} if always else {goal, a + 4}
        elif before >> 26 == 0 and before & 63 in (8, 9):
            after = set()  # jr, jalr
        if loaded(w):
            out += [f"{a:08X}: ${loaded(w)} is read at {n:08X}" for n in after if loaded(w) in reads(word(n))]
        if w >> 26 == 0 and w & 63 in (0x10, 0x12):
            soon = {n + 4 * k for n in after for k in (0, 1)}
            out += [f"{a:08X}: {n:08X} multiplies too soon" for n in soon if word(n) >> 26 == 0 and 0x18 <= word(n) & 63 <= 0x1B]
    return out


@unittest.skipUnless(HAVE, "no dumps in rom/")
class HazardTest(unittest.TestCase):
    def test_the_engine(self):
        old, exe = extract.exe_bytes(), engine.build(extract.exe_bytes(), {}, engine.Strings())
        word = lambda a: struct.unpack_from("<I", exe, a - engine.FILE_BASE)[0]  # noqa: E731
        self.assertEqual(broken(word, range(engine.CODE, engine.FONT - 8, 4)), [])
        hooks = [a for a in range(0x80013C00, 0x80060000, 4) if exe[a - engine.FILE_BASE:][:4] != old[a - engine.FILE_BASE:][:4]]
        self.assertGreater(len(hooks), 20)
        self.assertEqual(broken(word, sorted({a + d for a in hooks for d in (-4, 0, 4)})), [])

    def test_the_check_itself(self):
        def program(*words):
            return lambda a: dict(enumerate(words)).get(a // 4, 0)
        lbu, use, mflo, mult = 0x90820000, 0x00401021, 0x00001012, 0x00430018  # lbu v0,(a0); addu v0,v0,zero; mflo v0; mult v0,v1
        self.assertEqual(len(broken(program(0, lbu, use), range(4, 12, 4))), 1)
        self.assertEqual(broken(program(0, lbu, 0, use), range(4, 12, 4)), [])
        self.assertEqual(len(broken(program(0, mflo, 0, mult), range(4, 12, 4))), 1)
        self.assertEqual(broken(program(0, mflo, 0, 0, mult), range(4, 12, 4)), [])
        self.assertEqual(len(broken(program(0, 0x10000003, lbu, 0, 0, use), range(8, 12, 4))), 1)  # b over two, load in its slot


if __name__ == "__main__":
    unittest.main()
