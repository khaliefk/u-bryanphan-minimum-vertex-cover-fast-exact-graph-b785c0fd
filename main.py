import os
import sys

BIT = [1 << i for i in range(40)]


def cover_size(adj, n):
    """Exact minimum vertex cover size = n - (maximum independent set size)."""
    full = (1 << n) - 1
    degs = [a.bit_count() for a in adj]
    deg_sum = sum(degs)
    # Isolated vertices belong to every maximum independent set.
    add = 0
    alive = full
    for v in range(n):
        if degs[v] == 0:
            add += 1
            alive &= ~BIT[v]
    if not alive:
        return n - add

    # Leaf reduction (sparse graphs only): some maximum independent set
    # contains every leaf, so take the leaf and drop it and its neighbour.
    if deg_sum <= 9 * n:
        d = list(degs)
        stack = [v for v in range(n) if degs[v] == 1]
        while stack:
            v = stack.pop()
            if not (alive >> v) & 1:
                continue
            nb = adj[v] & alive
            if nb.bit_count() > 1:
                continue
            add += 1
            remove = BIT[v] | nb
            rem = remove
            while rem:
                b = rem & -rem
                u = b.bit_length() - 1
                rem ^= b
                nn = adj[u] & alive & ~remove
                while nn:
                    b2 = nn & -nn
                    w = b2.bit_length() - 1
                    nn ^= b2
                    d[w] -= 1
                    if d[w] <= 1:
                        stack.append(w)
            alive &= ~remove
        if not alive:
            return n - add

    # Solve each connected component separately and add the results.
    total = add
    rest = alive
    while rest:
        lsb = rest & -rest
        comp = lsb
        frontier = lsb
        while frontier:
            nb = 0
            f = frontier
            while f:
                b = f & -f
                nb |= adj[b.bit_length() - 1]
                f ^= b
            frontier = nb & rest & ~comp
            comp |= frontier
        rest &= ~comp
        k = comp.bit_count()
        if k == 1:
            total += 1
            continue

        adj_h = None
        start = comp
        if k >= 12:
            verts = []
            c = comp
            deg_c = [0] * n
            deg_sum_c = 0
            while c:
                b = c & -c
                v = b.bit_length() - 1
                c ^= b
                verts.append(v)
                dv = (adj[v] & comp).bit_count()
                deg_c[v] = dv
                deg_sum_c += dv
            if deg_sum_c <= 9 * k:
                # Relabel so low bit positions are the vertices that survive
                # longest when repeatedly removing a maximum-degree vertex
                # (reverse H-degeneracy order).  Greedy colouring of the
                # complement then picks high-complement-degree vertices
                # first, which tightens the colour bound in the search.
                maxd = max(deg_c[v] for v in verts)
                buckets = [0] * (maxd + 1)
                for v in verts:
                    buckets[deg_c[v]] |= BIT[v]
                alive_c = comp
                removal = []
                cur = maxd
                while alive_c:
                    while buckets[cur] == 0:
                        cur -= 1
                    b = buckets[cur] & -buckets[cur]
                    v = b.bit_length() - 1
                    buckets[cur] &= ~b
                    alive_c &= ~b
                    removal.append(v)
                    nb = adj[v] & alive_c
                    while nb:
                        b2 = nb & -nb
                        u = b2.bit_length() - 1
                        nb ^= b2
                        du = deg_c[u]
                        buckets[du] &= ~b2
                        deg_c[u] = du - 1
                        buckets[du - 1] |= b2
                order = removal[::-1]
                pos = [0] * n
                for i, v in enumerate(order):
                    pos[v] = i
                new_adj = [0] * k
                for i, v in enumerate(order):
                    m = adj[v] & comp
                    nm = 0
                    while m:
                        b = m & -m
                        m ^= b
                        nm |= BIT[pos[b.bit_length() - 1]]
                    new_adj[i] = nm
                full_k = (1 << k) - 1
                adj_h = tuple(full_k ^ new_adj[v] ^ BIT[v] for v in range(k))
                start = full_k
        if adj_h is None:
            adj_h = tuple(full ^ adj[v] ^ BIT[v] for v in range(n))

        # Cheap greedy independent sets (cliques in the complement) from
        # the first few vertices give a strong starting incumbent.
        best0 = 0
        c = start
        starts = 0
        while c and starts < 4:
            b = c & -c
            s = b.bit_length() - 1
            c ^= b
            starts += 1
            cnt = 1
            p = start & adj_h[s]
            while p:
                b2 = p & -p
                cnt += 1
                p &= adj_h[b2.bit_length() - 1]
            if cnt > best0:
                best0 = cnt

        # Maximum clique branch and bound on the complement graph
        # (Tomita-style): greedy colouring bounds each branch.
        def expand(p_mask, cur, best, adj_h=adj_h):
            order = []
            append = order.append
            uncolored = p_mask
            color = 0
            while uncolored:
                color += 64
                avail = uncolored
                while avail:
                    lsb = avail & -avail
                    v = lsb.bit_length() - 1
                    append(v | color)
                    uncolored &= ~lsb
                    avail &= ~lsb
                    avail &= ~adj_h[v]
            for code in reversed(order):
                if cur + (code >> 6) <= best:
                    return best
                v = code & 63
                if cur + 1 > best:
                    best = cur + 1
                new_p = p_mask & adj_h[v]
                if new_p:
                    best = expand(new_p, cur + 1, best)
                p_mask &= ~BIT[v]
            return best

        total += expand(start, 0, best0)
    return n - total


def solve(data):
    ints = list(map(int, data.split()))
    if not ints:
        return ""
    t = ints[0]
    i = 1
    out = []
    append = out.append
    bit = BIT
    for _ in range(t):
        n = ints[i]
        m = ints[i + 1]
        i += 2
        adj = [0] * n
        for u, v in zip(ints[i:i + 2 * m:2], ints[i + 1:i + 2 * m:2]):
            adj[u] |= bit[v]
            adj[v] |= bit[u]
        i += 2 * m
        append(str(cover_size(adj, n)))
    return "\n".join(out) + "\n"


def main():
    try:
        names = [x for x in os.listdir("/input") if x.endswith(".in")]
    except OSError:
        names = []
    if not names:
        sys.stdout.write(solve(sys.stdin.buffer.read()))
        return
    name = names[0]
    with open("/input/" + name, "rb") as fh:
        data = fh.read()
    with open("/output/" + name[:-2] + "out", "w") as fh:
        fh.write(solve(data))


if __name__ == "__main__":
    main()
