"""Fastest Python 3.13 Maze Shortest-Path Solver — make.fun entry.

Candidates considered (lessons check: speed tasks need the front-running
algorithm family, and the exact file contract must be tested locally):
1. deque BFS over cells — correct, but per-cell Python work on 320k cells.
2. A* with a heap — fewer cells on open grids, heap overhead everywhere.
3. Bitboard BFS — the whole frontier is one big int; each level expands
   in C-speed word operations. Chosen.

Contract: read /input/<id>.in (MAKEFUN_INPUT_DIR locally), mazes separated
by one empty line, write one answer line per maze to /output/<id>.out.
"""

import os

# One translation pass: '#' -> '0', every open cell ('.', 'S', 'E') -> '1'.
_TABLE = bytes(49 if c in b".SE" else 48 for c in range(256))


def solve_maze(block):
    """Shortest S->E moves in one maze block (bytes, rows joined by LF)."""
    width = block.find(b"\n")
    if width < 0:
        width = len(block)
    cells = block.replace(b"\n", b"")
    n = len(cells)
    rows = n // width
    # Bit string, first cell = most significant bit. '.'/'S'/'E' become '1'
    # via translation of the remaining alphabet.
    bits = cells.translate(_TABLE)
    open_mask = int(bits, 2)
    start = 1 << (n - 1 - cells.find(b"S"))
    goal = 1 << (n - 1 - cells.find(b"E"))
    if width == 1:
        col_first = col_last = open_mask | ((1 << n) - 1)
    else:
        col_first = int((b"1" + b"0" * (width - 1)) * rows, 2)
        col_last = int((b"0" * (width - 1) + b"1") * rows, 2)
    visited = start
    frontier = start
    dist = 0
    while frontier:
        dist += 1
        frontier = (
            ((frontier & ~col_first) << 1)
            | ((frontier & ~col_last) >> 1)
            | (frontier << width)
            | (frontier >> width)
        ) & open_mask & ~visited
        if frontier & goal:
            return dist
        visited |= frontier
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read().strip(b"\n")
    answers = [str(solve_maze(block)) for block in data.split(b"\n\n")]
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
