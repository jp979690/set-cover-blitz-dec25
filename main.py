#!/usr/bin/env python3
"""Set Cover Blitz: Minimum Subsets in Least CPU

Exact set cover: dominated-set pruning, greedy upper bound, then
branch and bound on the uncovered element with fewest covering
sets, lower-bounded by a maximal packing of disjoint elements.
Reads /input/<id>.in, writes /output/<id>.out.
"""
import os, sys
sys.setrecursionlimit(10000)

def solve_one(U, sets):
    full = (1 << U) - 1
    sets = [s for s in sets if s]
    union = 0
    for s in sets: union |= s
    if union != full:
        return -1
    # drop dominated sets (subset of another)
    sets = sorted(set(sets), key=lambda s: -s.bit_count())
    keep = []
    for s in sets:
        if not any(s | k == k for k in keep):
            keep.append(s)
    sets = keep
    by_elem = [[] for _ in range(U)]
    for i, s in enumerate(sets):
        m = s
        while m:
            b = m & -m
            by_elem[b.bit_length() - 1].append(i)
            m ^= b
    # greedy upper bound
    uncovered, greedy = full, 0
    while uncovered:
        best = max(sets, key=lambda s: (s & uncovered).bit_count())
        uncovered &= ~best
        greedy += 1
    best_ans = [greedy]
    max_size = max(s.bit_count() for s in sets)

    def lower_bound(uncovered):
        # packing: greedily pick elements no single set covers two of
        blocked, count, m = 0, 0, uncovered
        while m:
            b = m & -m
            e = b.bit_length() - 1
            if not (blocked >> e) & 1:
                count += 1
                for i in by_elem[e]:
                    blocked |= sets[i]
            m ^= b
        ceil_lb = -(-uncovered.bit_count() // max_size)
        return max(count, ceil_lb)

    def search(uncovered, chosen):
        if not uncovered:
            if chosen < best_ans[0]:
                best_ans[0] = chosen
            return
        if chosen + lower_bound(uncovered) >= best_ans[0]:
            return
        # branch on uncovered element with fewest covering sets
        m, pick, pick_sets = uncovered, -1, None
        while m:
            b = m & -m
            e = b.bit_length() - 1
            cands = by_elem[e]
            if pick_sets is None or len(cands) < len(pick_sets):
                pick, pick_sets = e, cands
                if len(cands) <= 2:
                    break
            m ^= b
        ordered = sorted(pick_sets,
                         key=lambda i: -(sets[i] & uncovered).bit_count())
        for i in ordered:
            search(uncovered & ~sets[i], chosen + 1)

    search(full, 0)
    return best_ans[0]

def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = sorted(os.listdir(in_dir))[0]
    data = list(map(int, open(os.path.join(in_dir, name), "rb").read().split()))
    it = iter(data)
    t = next(it, 0)
    answers = []
    for _ in range(t):
        U, M = next(it), next(it)
        sets = []
        for _ in range(M):
            k = next(it)
            mask = 0
            for _ in range(k):
                mask |= 1 << next(it)
            sets.append(mask)
        answers.append(str(solve_one(U, sets)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name.rsplit(".", 1)[0] + ".out"), "w") as h:
        h.write("\n".join(answers) + ("\n" if answers else ""))

if __name__ == "__main__":
    main()

# Revision 2026-12-25: re-ran locally, output verified.
