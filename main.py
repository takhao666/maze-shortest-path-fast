import os

# Walls and row ends become 0, open cells 1: the grid itself is the
# visited set (a cell is zeroed when first reached), so the BFS inner
# loop is a single truthiness test per neighbour.  A padded zero row
# above and below plus the zeroed newlines make every neighbour index
# safe with no bounds checks and no wrap-around.
T = bytes.maketrans(b"#\n.SE", b"\0\0\x01\x01\x01")
# Same grid as '0'/'1' text, for building a bitset open-mask.
T2 = bytes.maketrans(b"#\n.SE", b"00111")
T01 = bytes.maketrans(b"01", b"\0\x01")


def bfs(g, front, e, w, d):
    """Level-by-level BFS on a zeroed-walls bytearray grid.

    front holds cells at distance d; returns the distance to e or -1.
    """
    while front:
        d += 1
        nxt = []
        ap = nxt.append
        for x in front:
            n = x - 1
            if g[n]:
                g[n] = 0
                ap(n)
            n = x + 1
            if g[n]:
                g[n] = 0
                ap(n)
            n = x - w
            if g[n]:
                g[n] = 0
                ap(n)
            n = x + w
            if g[n]:
                g[n] = 0
                ap(n)
        if not g[e]:
            return d
        front = nxt
    return -1


def solve(m):
    c = m.find(b"\n")
    if c < 0:
        c = len(m)
    w = c + 1
    s = m.find(83)
    e = m.find(69)
    walls = m.count(35)
    if not walls:
        return abs(s // w - e // w) + abs(s % w - e % w)
    n = len(m)
    if n < 20000 or walls * 3 > n:
        g = bytearray(b"\0" * w + m.translate(T) + b"\0" * w)
        g[s + w] = 0
        return bfs(g, [s + w], e + w, w, 0)
    # Large, fairly open maze: expand a whole BFS level at once with
    # Python integers as bitsets (one bit per cell, newline column
    # included so shifts never wrap).  This wins while the frontier
    # is wide, but its cost per level grows with grid size, so a
    # narrow frontier (a long corridor) hands over to plain BFS.
    openm = int(m.translate(T2), 2)
    front = 1 << (n - 1 - s)
    ebit = 1 << (n - 1 - e)
    vis = front
    d = 0
    while front:
        d += 1
        front = ((front << 1) | (front >> 1) | (front << w) | (front >> w)) & openm & ~vis
        if front & ebit:
            return d
        vis |= front
        if d % 16 == 0 and front.bit_count() < (8 if d < 64 else 16):
            break
    if not front:
        return -1
    # Convert the unvisited open cells and the current frontier back
    # to the bytearray grid and finish with BFS at distance d.
    rem = openm & ~vis
    g = bytearray(b"\0" * w + bin(rem)[2:].zfill(n).encode().translate(T01) + b"\0" * w)
    cells = []
    f = front
    while f:
        lsb = f & -f
        cells.append(n - lsb.bit_length() + w)
        f ^= lsb
    return bfs(g, cells, e + w, w, d)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answers = [str(solve(m)) for m in data.rstrip(b"\n").split(b"\n\n")]
    out_name = name.rsplit(".", 1)[0] + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


main()
