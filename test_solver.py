import random
import time

from main import solve

SAMPLE_IN = b"""1
4 6
0 0 0 0
3 0 0 0
4 0 0 0
0 0 0 0
0 0 0 1
0 1 0 2
0 2 0 3
1 2 1 3
2 3 2 2
3 1 3 0
"""

SAMPLE_OUT = """1 2 3 4
3 4 1 2
4 3 2 1
2 1 4 3
"""


def latin(n, rng):
    base = [[(r + c) % n + 1 for c in range(n)] for r in range(n)]
    rows = list(range(n))
    rng.shuffle(rows)
    cols = list(range(n))
    rng.shuffle(cols)
    syms = list(range(1, n + 1))
    rng.shuffle(syms)
    return [[syms[base[rows[r]][cols[c]] - 1] for c in range(n)] for r in range(n)]


def make_case(n, rng):
    grid = latin(n, rng)
    cells = [(r, c) for r in range(n) for c in range(n)]
    rng.shuffle(cells)
    keep = rng.randint(2, 4)
    givens = {}
    for r, c in cells[:keep]:
        givens[(r, c)] = grid[r][c]
    ineqs = []
    used = set()
    target = rng.randint(n, 2 * n)
    tries = 0
    while len(ineqs) < target and tries < 200:
        tries += 1
        a = rng.randrange(n * n)
        b = rng.randrange(n * n)
        if a == b:
            continue
        key = (a, b) if a < b else (b, a)
        if key in used:
            continue
        used.add(key)
        ar, ac = divmod(a, n)
        br, bc = divmod(b, n)
        if grid[ar][ac] < grid[br][bc]:
            ineqs.append((a, b))
        elif grid[ar][ac] > grid[br][bc]:
            ineqs.append((b, a))
    return givens, ineqs


def render(cases):
    parts = [str(len(cases))]
    for n, givens, ineqs in cases:
        parts.append("%d %d" % (n, len(ineqs)))
        for r in range(n):
            parts.append(" ".join(str(givens.get((r, c), 0)) for c in range(n)))
        for a, b in ineqs:
            parts.append("%d %d %d %d" % (a // n, a % n, b // n, b % n))
    return ("\n".join(parts) + "\n").encode()


def check(cases, out):
    vals = list(map(int, out.split()))
    pos = 0
    for n, givens, ineqs in cases:
        g = []
        for _ in range(n):
            row = vals[pos:pos + n]
            pos += n
            assert sorted(row) == list(range(1, n + 1)), "row not Latin"
            g.append(row)
        for c in range(n):
            assert sorted(g[i][c] for i in range(n)) == list(range(1, n + 1)), "column not Latin"
        for (r, c), v in givens.items():
            assert g[r][c] == v, "given violated"
        for a, b in ineqs:
            assert g[a // n][a % n] < g[b // n][b % n], "inequality violated"
    assert pos == len(vals), "extra output values"


def main():
    assert solve(SAMPLE_IN) == SAMPLE_OUT, "sample mismatch"
    assert solve(b"") == "", "empty input must produce no output"
    rng = random.Random(1234)
    for n in range(4, 9):
        cases = []
        for _ in range(5):
            givens, ineqs = make_case(n, rng)
            cases.append((n, givens, ineqs))
        check(cases, solve(render(cases)))
    big = []
    for _ in range(32):
        givens, ineqs = make_case(8, rng)
        big.append((8, givens, ineqs))
    data = render(big)
    t0 = time.perf_counter()
    out = solve(data)
    dt = time.perf_counter() - t0
    check(big, out)
    print("N=8 batch of 32: %.4f s" % dt)
    print("all tests passed")


if __name__ == "__main__":
    main()
