"""What the English EXE makes of single movie frames, without playing the movie: its own code (tools/asm/movies.asm) runs in an
emulated CPU on frames decoded by ffmpeg. Needs tools/movies.py run once and the unicorn package.

    python -X utf8 tools/debug/movshow.py OUT.png MOV036:280 MOV073:1200-1210 MOV036:221-339:7 ...   movie:frame from 0, or a
                                                                                  range, or every n-th frame of a range
    python -X utf8 tools/debug/movshow.py OUT.png --subs MOV037 [MOV038 ...]      the middle of every subtitle
    --exe FILE     the executable (default work/build/en/EXE, what build.py made last)

Prints what the costliest frame and strip take, in about the console's cycles: an instruction 1, a read from memory 4 more, a
multiplication 6 more. A frame lasts 2.26 million cycles, and the decoder needs most of them.
"""
import struct
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path += [str(ROOT), str(ROOT / "tools"), str(ROOT / "tests")]

import engine  # noqa: E402
import moviedata  # noqa: E402
import movies  # noqa: E402
import movtext  # noqa: E402

W, H, STRIPS, ROW = 320, 240, 20, 48
FRAME, BUFFERS, DEC, PIXELS = 0x8006CC6C, 0x8006CC50, 0x8006F5C0, 0x80170000
CALLS = {"begin": 0x80030A98, "end": 0x80030B18, "frame": 0x8003057C, "strip": 0x80030064}  # where the player calls the engine
RETURNS = (0x8004C8FC, 0x8003006C, 0x8005A798, 0x800209D0)  # where the engine goes on in the game: nothing happens here


def scratch(exe: bytes) -> int:
    """Address of the engine's scratch memory: 0xCC bytes nobody may count on."""
    return 0x80010000 + struct.unpack_from("<I", exe, 0x1C)[0] + engine.MOVIE_BUFFERS


class Player:
    def __init__(self, exe: bytes, count: bool = False):
        from test_engine import Machine
        self.m, self.spent = Machine(exe), 0
        self.m.uc.mem_map(0x1F800000, 0x1000)  # the CPU's own fast memory: 1 KB
        self.m.uc.mem_write(0x1F800000, b"\xCC" * 0x400)
        self.at = {name: 0x80000000 | (struct.unpack("<I", self.m.read(a, 4))[0] & 0x3FFFFFF) << 2 for name, a in CALLS.items()}
        for address in RETURNS:
            self.m.write(address, struct.pack("<2I", 0x03E00008, 0))
        self.m.write(scratch(exe), b"\xCC" * engine.SCRATCH_SIZE)
        self.m.write(BUFFERS, struct.pack("<I", scratch(exe) - 0x35A00))
        if count:
            import unicorn
            self.cost = {}
            self.m.uc.hook_add(unicorn.UC_HOOK_BLOCK, self.block)

    def block(self, _uc, at, size, _data):
        if at not in self.cost:
            fast, self.cost[at] = set(), 0  # fast: registers with an address in the CPU's own memory, made by adding $t8
            for w in struct.unpack(f"<{size // 4}I", self.m.read(at & 0xFFFFFFFF, size // 4 * 4)):
                op = w >> 26
                if op == 0 and w & 0x3F == 0x21 and w >> 16 & 31 == 24:
                    fast.add(w >> 11 & 31)
                multiply, load = op == 0 and w & 0x3F in (0x18, 0x19), 0x20 <= op <= 0x26 and w >> 21 & 31 not in fast
                self.cost[at] += 1 + 6 * multiply + 4 * load
        self.spent += self.cost[at]

    def start(self, movie: str) -> None:
        self.m.call(self.at["begin"], 0, 0, int(movie[3:]))

    def stop(self) -> None:
        self.m.call(self.at["end"], 0)

    def before(self, number: int) -> None:
        """The frames before `number`, without their pictures: enough to pass all cards before (one a frame) and prepare its own."""
        for n in range(max(0, number - moviedata.GAP - len(movtext.cards())), number):
            self.prepare(n)

    def prepare(self, number: int) -> None:
        self.m.write(FRAME, struct.pack("<I", number + 1))
        self.m.call(self.at["frame"], 0, 0)

    def frame(self, im: Image.Image, number: int) -> tuple[Image.Image, int, int]:
        """(the frame as shown, cycles in all, cycles of the costliest strip); frames count from 0."""
        self.spent = 0
        self.prepare(number)
        total, most, out = self.spent, 0, Image.new("RGB", (W, H))
        half = number & 1  # the player changes buffers and screen halves
        self.m.write(DEC + 0x0C, struct.pack("<2I", PIXELS, PIXELS + ROW * H))
        self.m.write(DEC + 0x18, struct.pack("<8h", 0, 0, 480, 240, 0, 240, 480, 240))
        self.m.write(DEC + 0x28, struct.pack("<I", half))
        for n in range(STRIPS):
            buffer = PIXELS + (n & 1) * ROW * H
            self.m.write(DEC + 0x14, struct.pack("<I", n & 1))
            self.m.write(DEC + 0x2C, struct.pack("<4h", n * 24, half * 240, 24, 240))
            self.m.write(buffer, im.crop((n * 16, 0, n * 16 + 16, H)).tobytes())
            self.spent = 0
            self.m.call(self.at["strip"])
            total, most = total + self.spent, max(most, self.spent)
            out.paste(Image.frombytes("RGB", (16, H), self.m.read(buffer, ROW * H)), (n * 16, 0))
        return out, total, most


def frames(movie: str, numbers: list[int]) -> dict[int, Image.Image]:
    numbers = sorted(set(numbers))
    pick = "select='" + "+".join(f"eq(n,{n})" for n in numbers) + "'"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(movies.raw(movie)), "-vf", pick, "-fps_mode", "passthrough", "-frames:v",
                          str(len(numbers)), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True,
                         stdin=subprocess.DEVNULL).stdout
    size = W * H * 3
    return {n: Image.frombytes("RGB", (W, H), raw[k * size:(k + 1) * size]) for k, n in enumerate(numbers)}


def played(exe: bytes, movie: str, numbers: list[int]) -> list[tuple[int, Image.Image, int, int]]:
    """[(frame, picture, cycles, cycles of a strip)]"""
    player, out = Player(exe, count=True), []
    player.start(movie)
    for n, im in frames(movie, numbers).items():
        player.before(n)
        out.append((n, *player.frame(im, n)))
    return out


def main() -> int:
    args = sys.argv[1:]
    exe = ROOT / "work/build/en/EXE"
    if "--exe" in args:
        at = args.index("--exe")
        exe = Path(args[at + 1])
        del args[at:at + 2]
    if len(args) < 2:
        print(__doc__)
        return 2
    want: dict[str, list[int]] = {}
    if args[1] == "--subs":
        for movie in args[2:]:
            want[movie] = [(a + b) // 2 for a, b, _t in moviedata.spans([r for r in movtext.table("subs.tsv") if r["id"].startswith(movie + ":")])]
    else:
        for arg in args[1:]:
            movie, part, *step = arg.split(":")
            a, _dash, b = part.partition("-")
            want.setdefault(movie, []).extend(range(int(a), int(b or a) + 1, int(step[0]) if step else 1))
    with ProcessPoolExecutor(4) as pool:  # unicorn does not run in threads
        found = list(pool.map(played, [exe.read_bytes()] * len(want), want, want.values()))
    shots = [(f"{movie}:{n}", *rest) for movie, of in zip(want, found) for n, *rest in of]
    across = min(4, len(shots))
    sheet = Image.new("RGB", (across * (W + 4), -(-len(shots) // across) * (H + 12)), (0, 90, 0))
    for k, (name, im, total, _most) in enumerate(shots):
        x, y = k % across * (W + 4), k // across * (H + 12)
        sheet.paste(im, (x, y + 12))
        ImageDraw.Draw(sheet).text((x, y), f"{name}  {total / 1e6:.2f}M", (255, 255, 0))
    sheet.save(args[0])
    worst = max(shots, key=lambda s: s[2])
    print(f"{len(shots)} frames; costliest {worst[0]}: {worst[2]} cycles, at most {max(s[3] for s in shots)} in one strip")
    return 0


if __name__ == "__main__":
    sys.exit(main())
