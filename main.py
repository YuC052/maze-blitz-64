import os
import sys

# '.' -> '1', '#' -> '0', 'S' -> '1', 'E' -> '1'
_TABLE = bytes.maketrans(b".#SE", b"1011")
# '#' -> 0, everything else in a maze row -> 1 (for the cell-BFS fallback)
_OPEN_TABLE = bytes(0 if i == 35 else 1 for i in range(256))


def _cell_bfs(rows, r, c, s_pos, e_pos):
    """Bidirectional BFS over individual cells (padded grid, no edge checks).

    Used only when the bit-parallel search needs very many layers, which
    means a long thin corridor where per-cell work beats big-int shifts.
    s_pos/e_pos use the rotated bit coordinates; convert back to row/col.
    """
    stride = c + 2
    grid = bytearray((r + 2) * stride)
    for i, row in enumerate(rows):
        start = (i + 1) * stride + 1
        grid[start:start + c] = row.translate(_OPEN_TABLE)

    def to_padded(p):
        row = r - 1 - p // stride
        col = c - p % stride
        return (row + 1) * stride + col + 1

    s = to_padded(s_pos)
    e = to_padded(e_pos)
    dist_a = [-1] * len(grid)
    dist_b = [-1] * len(grid)
    dist_a[s] = 0
    dist_b[e] = 0
    front_a = [s]
    front_b = [e]
    da = db = 0
    g = grid
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            da += 1
            nxt = []
            append = nxt.append
            for p in front_a:
                nb = p - 1
                if g[nb] and dist_a[nb] < 0:
                    if dist_b[nb] >= 0:
                        return da + dist_b[nb]
                    dist_a[nb] = da
                    append(nb)
                nb = p + 1
                if g[nb] and dist_a[nb] < 0:
                    if dist_b[nb] >= 0:
                        return da + dist_b[nb]
                    dist_a[nb] = da
                    append(nb)
                nb = p - stride
                if g[nb] and dist_a[nb] < 0:
                    if dist_b[nb] >= 0:
                        return da + dist_b[nb]
                    dist_a[nb] = da
                    append(nb)
                nb = p + stride
                if g[nb] and dist_a[nb] < 0:
                    if dist_b[nb] >= 0:
                        return da + dist_b[nb]
                    dist_a[nb] = da
                    append(nb)
            front_a = nxt
        else:
            db += 1
            nxt = []
            append = nxt.append
            for p in front_b:
                nb = p - 1
                if g[nb] and dist_b[nb] < 0:
                    if dist_a[nb] >= 0:
                        return db + dist_a[nb]
                    dist_b[nb] = db
                    append(nb)
                nb = p + 1
                if g[nb] and dist_b[nb] < 0:
                    if dist_a[nb] >= 0:
                        return db + dist_a[nb]
                    dist_b[nb] = db
                    append(nb)
                nb = p - stride
                if g[nb] and dist_b[nb] < 0:
                    if dist_a[nb] >= 0:
                        return db + dist_a[nb]
                    dist_b[nb] = db
                    append(nb)
                nb = p + stride
                if g[nb] and dist_b[nb] < 0:
                    if dist_a[nb] >= 0:
                        return db + dist_a[nb]
                    dist_b[nb] = db
                    append(nb)
            front_b = nxt
    return -1


def _solve_one(rows, r, c):
    # Each row becomes a (C+2)-bit chunk with a zero border bit on both
    # sides, so horizontal shifts land in the border instead of wrapping.
    stride = c + 2
    joined = b"#" + b"##".join(rows) + b"#"
    open_mask = int(joined.translate(_TABLE), 2)
    sp = joined.find(83)  # 'S'
    ep = joined.find(69)  # 'E'
    s_pos = (r - 1 - sp // stride) * stride + (stride - 1 - sp % stride)
    e_pos = (r - 1 - ep // stride) * stride + (stride - 1 - ep % stride)
    front_a = visited_a = 1 << s_pos
    front_b = visited_b = 1 << e_pos
    count_a = count_b = 1
    da = db = 0
    layers = 0
    sparse = 0
    while front_a and front_b:
        layers += 1
        # A long run of tiny frontiers means a thin corridor: big-int
        # shifts over the whole grid then cost more than per-cell work.
        if count_a + count_b <= 6:
            sparse += 1
            if sparse > 40:
                return _cell_bfs(rows, r, c, s_pos, e_pos)
        else:
            sparse = 0
        if layers > 700:
            return _cell_bfs(rows, r, c, s_pos, e_pos)
        if count_a <= count_b:
            f = front_a
            nxt = ((f << 1) | (f >> 1) | (f << stride)
                   | (f >> stride)) & open_mask & ~visited_a
            da += 1
            if nxt & visited_b:
                return da + db
            visited_a |= nxt
            front_a = nxt
            count_a = nxt.bit_count()
        else:
            f = front_b
            nxt = ((f << 1) | (f >> 1) | (f << stride)
                   | (f >> stride)) & open_mask & ~visited_b
            db += 1
            if nxt & visited_a:
                return da + db
            visited_b |= nxt
            front_b = nxt
            count_b = nxt.bit_count()
    return -1


def solve_batch(data):
    tokens = data.split()
    if not tokens:
        return b""
    t = int(tokens[0])
    idx = 1
    out = []
    append = out.append
    for _ in range(t):
        r = int(tokens[idx])
        c = int(tokens[idx + 1])
        idx += 2
        rows = tokens[idx:idx + r]
        idx += r
        append(str(_solve_one(rows, r, c)))
    return ("\n".join(out) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    names = []
    try:
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
        for name in sorted(names):
            with open(os.path.join(in_dir, name), "rb") as fh:
                result = solve_batch(fh.read())
            with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
                fh.write(result)
    else:
        data = sys.stdin.buffer.read()
        if data.strip():
            sys.stdout.buffer.write(solve_batch(data))


if __name__ == "__main__":
    main()
