"""Builds the English executable: the text engine (tools/asm/engine.asm, movies.asm), its font and the strings of the EXE.

The payload lies between the game's BSS and its heap, so the EXE file grows to reach it (docs/re/engine.md):
CODE, FONT (tools/font.py), PTRS (u32 addresses of up to MAX_STRINGS strings), the strings, then the movies' data
(tools/moviedata.py). A string of the original EXE stays where it is and becomes the 3-byte code [str:N]: no reference to
it has to change. While a movie plays, movies.asm works in SCRATCH_SIZE bytes behind the player's buffers.
"""
import struct
import subprocess
import tempfile
from pathlib import Path

import font
import gametext
import moviedata

ROOT = Path(__file__).resolve().parents[1]
FILE_BASE = 0x80010000 - 0x800  # address of file offset 0
BSS_END = 0x800963E0
CODE = 0x800963F0
FONT = CODE + 0x2400
PTRS = FONT + 0xA00
MAX_STRINGS = 768  # the codes can count to 1023
STRINGS = PTRS + 4 * MAX_STRINGS
MOVIE_BUFFERS = 8 + 0x100000 + 0x35A00  # from the start of the heap: header of its one block, its first four chunks, the
SCRATCH_SIZE = moviedata.SCRATCH        # movie player's buffers; what is left of the fifth chunk
LIMIT = 0x800AF800  # the heap must keep the game's one block of 0x140000 bytes, below 801F0000 (tools/debug/warp.lua, stack)
SCRIPT_BUFFER = 0x5800  # bytes for a script of TALK.BPE, packed or not (0x5000 in the original); two fill their pool up


class Strings:
    """The engine's string table: add() returns the [str:N] code of a string, one entry for equal ones."""

    def __init__(self):
        self.items: list[bytes] = []
        self.index: dict[bytes, int] = {}

    def add(self, raw: bytes) -> bytes:
        if 0 in raw or 4 in raw:  # 4: the menus' copy routine follows one level only
            raise ValueError(f"zero or nested string in {raw!r}")
        if raw not in self.index:
            self.index[raw] = len(self.items)
            self.items.append(raw)
        return gametext.number_code("str", self.index[raw])

    def layout(self) -> tuple[bytes, bytes]:
        """(pointer table, strings)"""
        if len(self.items) > MAX_STRINGS:
            raise ValueError(f"{len(self.items)} strings, the table holds {MAX_STRINGS}")
        table, body = bytearray(), bytearray()
        for raw in self.items:
            table += struct.pack("<I", STRINGS + len(body))
            body += raw + b"\0"
        return bytes(table), bytes(body)


def armips() -> Path:
    found = next((p for p in (ROOT / "tools/armips").glob("armips*") if p.is_file()), None)
    if found is None:
        raise FileNotFoundError("tools/armips is missing (see AGENTS.md)")
    return found


def assemble(exe: bytes, end: int, movies: int, listing: Path | None = None) -> bytes:
    """The EXE with the code and hooks in it. `end`: start of the heap, `movies`: address of the movies' data."""
    symbols = {"CODE": CODE, "FONT": FONT, "PTRS": PTRS, "PAYLOAD_END": end, "SCRIPT_BUFFER": SCRIPT_BUFFER, "MOVIES": movies,
               "MOVIE_COUNT": moviedata.COUNT, "SCRATCH": end + MOVIE_BUFFERS, "SCRATCH_SIZE": SCRATCH_SIZE,
               "STATE_SIZE": moviedata.STATE_SIZE, "BITS_SIZE": moviedata.BITS_SIZE, "SLOTS_SIZE": moviedata.SLOTS_SIZE}
    (ROOT / "work").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="asm_", dir=ROOT / "work") as tmp:
        target = Path(tmp) / "exe.bin"
        target.write_bytes(exe)
        args = [str(armips()), str(ROOT / "tools/asm/engine.asm"), "-erroronwarning", "-strequ", "EXE_FILE",
                target.as_posix(), "-strequ", "MOVIES_ASM", (ROOT / "tools/asm/movies.asm").as_posix()]
        for name, value in symbols.items():
            args += ["-equ", name, f"0x{value:X}"]
        if listing:
            args += ["-sym2", str(listing)]
        r = subprocess.run(args, cwd=tmp, capture_output=True, text=True, errors="replace")
        if r.returncode:
            raise RuntimeError(f"armips failed:\n{r.stdout}{r.stderr}")
        return target.read_bytes()


def build(exe: bytes, texts: dict[int, bytes], strings: Strings, pointers: dict[int, bytes] | None = None,
          listing: Path | None = None) -> bytes:
    """The executable with the engine in it and the strings at the addresses of `texts` replaced (bytes, no zero).

    `pointers`: {address of a pointer word: string} for the few strings that don't go through the engine's routines."""
    out = bytearray(exe)
    for address, raw in texts.items():
        at = address - FILE_BASE
        room = exe.index(b"\0", at) - at
        code = strings.add(raw) if room >= 3 else raw  # 威力 and the like leave room for the code, one character doesn't
        if len(code) > room:
            raise ValueError(f"{address:08X}: {len(raw)} bytes, and the original's {room} don't hold the code that replaces it")
        out[at:at + room] = code.ljust(room, b"\0")
    table, body = strings.layout()
    for word, raw in (pointers or {}).items():
        struct.pack_into("<I", out, word - FILE_BASE, STRINGS + len(body))
        body += raw + b"\0"
    movies = -(-(STRINGS + len(body)) // 4) * 4
    films = moviedata.layout(movies)
    size = -(-(movies + len(films) - FILE_BASE) // 0x800) * 0x800
    end = FILE_BASE + size
    if end > LIMIT:
        raise ValueError(f"payload ends at {end:08X}, over the limit {LIMIT:08X}")
    out += bytes(size - len(out))
    for address, data in ((FONT, font.table()), (PTRS, table), (STRINGS, body), (movies, films)):
        out[address - FILE_BASE:address - FILE_BASE + len(data)] = data
    struct.pack_into("<I", out, 0x1C, size - 0x800)  # header: bytes to load
    return assemble(bytes(out), end, movies, listing)
