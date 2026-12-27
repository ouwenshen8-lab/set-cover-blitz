import os
import sys

sys.setrecursionlimit(10000)

BIT_INDEX = {1 << i: i for i in range(40)}


def solve_one(U, masks):
    full = (1 << U) - 1
    # Dedupe, drop empty sets, check feasibility.
    masks = list({m for m in masks if m})
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    if full in masks:
        return 1
    # Remove dominated sets (a set contained in another is never needed).
    masks.sort(key=int.bit_count, reverse=True)
    keep = []
    keep_sizes = []
    for m in masks:
        size = m.bit_count()
        dominated = False
        for k, ks in zip(keep, keep_sizes):
            if ks == size:
                break
            if m & ~k == 0:
                dominated = True
                break
        if not dominated:
            keep.append(m)
            keep_sizes.append(size)
    masks = keep

    # Renumber elements by increasing degree: the lowest uncovered bit is
    # then (approximately) a minimum-degree element, and greedy packing in
    # bit order tends to pick low-degree elements first.
    deg0 = [0] * U
    for m in masks:
        mm = m
        while mm:
            b = mm & -mm
            deg0[BIT_INDEX[b]] += 1
            mm ^= b
    order = sorted(range(U), key=deg0.__getitem__)
    pos = [0] * U
    for new, old in enumerate(order):
        pos[old] = new
    renumbered = []
    for m in masks:
        nm = 0
        mm = m
        while mm:
            b = mm & -mm
            nm |= 1 << pos[BIT_INDEX[b]]
            mm ^= b
        renumbered.append(nm)
    masks = renumbered

    # cover[e]: sets containing e, largest first.
    # conflict[e]: elements sharing a set with e (for the packing bound).
    cover = [[] for _ in range(U)]
    for m in masks:
        mm = m
        while mm:
            b = mm & -mm
            cover[BIT_INDEX[b]].append(m)
            mm ^= b
    for cs in cover:
        cs.sort(key=int.bit_count, reverse=True)
    cover = [tuple(cs) for cs in cover]
    conflict = [0] * U
    for e in range(U):
        c = 0
        for m in cover[e]:
            c |= m
        conflict[e] = c
    conflict = tuple(conflict)

    # pref[k]: most elements any k sets can cover (sum of k largest sizes).
    sizes = sorted((m.bit_count() for m in masks), reverse=True)
    pref = [0]
    for s in sizes:
        pref.append(pref[-1] + s)

    # Greedy upper bound.
    uncovered = full
    ub = 0
    while uncovered:
        gains = [(m & uncovered).bit_count() for m in masks]
        uncovered &= ~masks[gains.index(max(gains))]
        ub += 1

    lb = 1
    while pref[lb] < U:
        lb += 1
    if lb >= ub:
        return ub

    failed = {}

    # Default arguments bind hot data as locals for the recursive search.
    def dfs(unc, k, cover=cover, conflict=conflict, pref=pref,
            failed=failed, bit_index=BIT_INDEX):
        # Can `unc` be covered with at most k sets?
        while True:
            if not unc:
                return True
            if k <= 0 or unc.bit_count() > pref[k]:
                return False
            if failed.get(unc, -1) >= k:
                return False
            # Packing lower bound: greedily pick uncovered elements no two
            # of which share a set; each needs a distinct set.
            pack = 0
            rest = unc
            first_e = -1
            while rest:
                b = rest & -rest
                e = bit_index[b]
                if first_e < 0:
                    first_e = e
                pack += 1
                if pack > k:
                    return False
                rest &= ~conflict[e]
            if pack >= k - 1:
                # A second packing, from the high end, sometimes exceeds k
                # where the first did not.
                pack2 = 0
                rest = unc
                while rest:
                    e = rest.bit_length() - 1
                    pack2 += 1
                    if pack2 > k:
                        return False
                    rest &= ~conflict[e]
            if k == 1:
                # One set must contain all of unc; it must cover first_e.
                for m in cover[first_e]:
                    if unc & ~m == 0:
                        return True
                return False
            # Branch on first_e (low degree after renumbering).  Candidate
            # sets are reduced to their uncovered part; dominated candidates
            # (uncovered part contained in another candidate's) are dropped.
            keep = []
            for m in cover[first_e]:
                mm = m & unc
                if mm == unc:
                    return True
                dominated = False
                for kk in keep:
                    if mm & ~kk == 0:
                        dominated = True
                        break
                if not dominated:
                    keep.append(mm)
            if len(keep) == 1:
                unc ^= keep[0]
                k -= 1
                continue
            keep.sort(key=int.bit_count, reverse=True)
            for mm in keep:
                if dfs(unc ^ mm, k - 1):
                    return True
            if k > failed.get(unc, -1):
                failed[unc] = k
            return False

    # Iterative deepening from the lower bound: proving k impossible is
    # cheapest for small k, and the first feasible k is the optimum.
    for k in range(lb, ub):
        if dfs(full, k):
            return k
    return ub


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    pos = 1
    out = []
    for _ in range(nums[0]):
        U = nums[pos]
        M = nums[pos + 1]
        pos += 2
        masks = []
        for _ in range(M):
            k = nums[pos]
            pos += 1
            m = 0
            for j in range(pos, pos + k):
                m |= 1 << nums[j]
            pos += k
            masks.append(m)
        out.append(str(solve_one(U, masks)))
    return ("\n".join(out) + "\n").encode()


def main():
    try:
        names = [x for x in os.listdir("/input") if x.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        result = solve(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "wb") as f:
            f.write(result)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
