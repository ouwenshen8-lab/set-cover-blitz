# Set Cover Blitz — exact minimum set cover

[![make.fun competition](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/c/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/ouwenshen8-lab/set-cover-blitz/rank.svg)](https://make.fun/c/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/ouwenshen8-lab/set-cover-blitz/reward.svg)](https://make.fun/c/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

Exact solver for batches of set-cover instances (T ≤ 64, universe U ≤ 40,
M ≤ 64 subsets): prints the minimum number of subsets covering the universe
for each instance, or `-1` when some element is in no subset. Pure Python
standard library, single file `main.py`.

## How it runs

On the make.fun graders each run reads the batch from `/input/<id>.in` and
writes answers to `/output/<id>.out`. For local use, if `/input` has no
`.in` file it falls back to standard input / standard output:

```sh
python3 main.py < sample.txt
```

Input: first line `T`; each instance is a line `U M` followed by `M` lines,
each `k` followed by `k` element indices in `[0, U-1]`. Output: one integer
per line, in instance order.

## Approach

- Subsets are Python integer bitmasks; duplicates, empty sets and dominated
  sets (contained in another set) are removed, and impossibility is detected
  from the union of all sets.
- Elements are renumbered by increasing degree, so the lowest uncovered bit
  is approximately a minimum-degree element and greedy packing in bit order
  picks low-degree elements first.
- A greedy cover gives an upper bound; the sum of the k largest set sizes
  gives a first lower bound. The optimum is then found by iterative
  deepening: a depth-first decision search asks "can the uncovered set be
  covered with k sets?" for k from the lower bound upward.
- The decision search branches on the lowest uncovered element, drops
  candidate sets whose uncovered part is dominated by another candidate's,
  and prunes with a packing lower bound (uncovered elements no two of which
  share a set each need a distinct set — computed greedily from both ends of
  the bit order), the largest-sizes bound, and a memo of failed
  (uncovered mask, k) states shared across deepening levels.

## Testing

Verified against the competition kit's four public examples, a brute-force
oracle on 3000 random small instances, edge cases (empty sets, duplicates,
full set, singletons, impossible instances), and generated batches mimicking
the hidden-test makers (fixed subset sizes, per-element chance, fixed
element degree, hidden covers, graph neighborhoods).
