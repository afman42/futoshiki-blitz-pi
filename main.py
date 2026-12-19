import os
import sys

_CACHE = {}


def _struct(n):
    s = _CACHE.get(n)
    if s is not None:
        return s
    nn = n * n
    full = (1 << (n + 1)) - 2
    peers = []
    for c in range(nn):
        r, col = divmod(c, n)
        ps = []
        base = r * n
        for k in range(n):
            if base + k != c:
                ps.append(base + k)
        for k in range(n):
            idx = k * n + col
            if idx != c:
                ps.append(idx)
        peers.append(tuple(ps))
    units = []
    for r in range(n):
        units.append(tuple(r * n + k for k in range(n)))
    for col in range(n):
        units.append(tuple(k * n + col for k in range(n)))
    units = tuple(units)
    lt = [0] * (n + 1)
    gt = [0] * (n + 1)
    for v in range(1, n + 1):
        lt[v] = (1 << v) - 2
        gt[v] = full & ~((1 << (v + 1)) - 1)
    pdeg = tuple(len(p) for p in peers)
    s = (peers, units, full, lt, gt, pdeg)
    _CACHE[n] = s
    return s


def _propagate(dom, stack, peers, units, full, adj):
    while True:
        while stack:
            c = stack.pop()
            d = dom[c]
            if d == 0:
                return False
            if d & (d - 1) == 0:
                for p in peers[c]:
                    pd = dom[p]
                    if pd & d:
                        nd = pd & ~d
                        if nd == 0:
                            return False
                        dom[p] = nd
                        stack.append(p)
            for a, b in adj[c]:
                da = dom[a]
                db = dom[b]
                if da == 0 or db == 0:
                    return False
                low = da & -da
                hi = 1 << (db.bit_length() - 1)
                na = da & (hi - 1)
                if na != da:
                    dom[a] = na
                    if na == 0:
                        return False
                    stack.append(a)
                nb = db & ~(low | (low - 1))
                if nb != db:
                    dom[b] = nb
                    if nb == 0:
                        return False
                    stack.append(b)
        changed = False
        for u in units:
            once = 0
            twice = 0
            for c in u:
                d = dom[c]
                twice |= once & d
                once |= d
            if once != full:
                return False
            hs = once & ~twice
            while hs:
                bit = hs & -hs
                hs ^= bit
                for c in u:
                    if dom[c] & bit:
                        if dom[c] != bit:
                            dom[c] = bit
                            stack.append(c)
                            changed = True
                        break
        if not changed:
            return True


def _search(dom, stack, peers, units, full, adj, deg):
    if not _propagate(dom, stack, peers, units, full, adj):
        return None
    best = -1
    bc = 1 << 30
    bd = -1
    for c, d in enumerate(dom):
        if d & (d - 1):
            k = d.bit_count()
            if k < bc or (k == bc and deg[c] > bd):
                bc = k
                bd = deg[c]
                best = c
    if best < 0:
        return dom
    d = dom[best]
    while d:
        bit = d & -d
        d ^= bit
        nd = dom[:]
        nd[best] = bit
        res = _search(nd, [best], peers, units, full, adj, deg)
        if res is not None:
            return res
    return None


def solve(data: bytes) -> str:
    if not data or not data.strip():
        return ""
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        peers, units, full, lt, gt, pdeg = _struct(n)
        nn = n * n
        dom = [full] * nn
        for i in range(nn):
            v = nums[pos + i]
            if v:
                dom[i] = 1 << v
        pos += nn
        adj = [[] for _ in range(nn)]
        for _j in range(k):
            r1 = nums[pos]
            c1 = nums[pos + 1]
            r2 = nums[pos + 2]
            c2 = nums[pos + 3]
            pos += 4
            a = r1 * n + c1
            b = r2 * n + c2
            adj[a].append((a, b))
            adj[b].append((a, b))
        deg = list(pdeg)
        for c in range(nn):
            deg[c] += len(adj[c])
        sol = _search(dom, list(range(nn)), peers, units, full, adj, deg)
        if sol is None:
            sol = dom
        for r in range(n):
            out.append(" ".join(str(sol[r * n + c].bit_length() - 1) for c in range(n)))
    if not out:
        return ""
    return "\n".join(out) + "\n"


def main():
    ind = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = sorted(x for x in os.listdir(ind) if x.endswith(".in"))
    except OSError:
        names = []
    if names:
        os.makedirs(outd, exist_ok=True)
        for name in names:
            with open(os.path.join(ind, name), "rb") as f:
                data = f.read()
            res = solve(data)
            with open(os.path.join(outd, name[:-3] + ".out"), "w") as f:
                f.write(res)
    else:
        data = sys.stdin.buffer.read()
        res = solve(data)
        if res:
            sys.stdout.write(res)


if __name__ == "__main__":
    main()
