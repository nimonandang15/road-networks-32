# 32 Road Networks: Fastest Python Shortest Paths

[![competition](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/nimonandang15/road-networks-32/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/nimonandang15/road-networks-32/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

A fast Python 3.13 program that, for each of up to 32 directed road
networks, reports how many nodes are reachable from the dispatch hubs
and the sum of their shortest distances from the nearest hub.

How it works:

- Every integer in the input is parsed in one C-level sweep
  (`map(int, data.split())`), and each road is packed into a single
  int — target node shifted above the road length — in per-node lists
  built by zipping strided slices of the parsed integers.
- Trivial maps (every node a hub, or no roads) are answered without
  building anything.
- Dense maps with far more roads than node pairs first collapse
  parallel roads to the shortest one through a flat matrix, so the
  search relaxes each ordered pair at most once.
- All-zero road lengths are counted with a plain stack walk. Tiny
  lengths (bitwise OR of all lengths at most 31) use Dial buckets: a
  circular array of lists indexed by distance modulo OR + 1, which
  always exceeds the largest length, so pending distances span less
  than one full turn. A C-level sample of the first lengths decides
  whether the build loop needs to accumulate that OR at all, so
  ordinary maps pay nothing for the check.
- Everything else runs one multi-source Dijkstra per map over the C
  heap implementation (`_heapq`, avoiding the compile cost of the
  Python `heapq` module), with heap entries packed as
  (distance, node) in a single int so comparisons never build tuples.
  The search stops as soon as every node is settled, and cyclic
  garbage collection is disabled since the program builds no cycles.

## Run it

The grader mounts one test case at `/input/<id>.in` and reads the
answers from `/output/<id>.out` (the directories can be overridden
with the `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` environment
variables). With no input file present it falls back to standard
input/output:

```sh
printf '1\n5 6 2\n0 3\n0 1 4\n1 2 2\n3 2 1\n2 4 5\n0 4 10\n3 1 10\n' | python3 -P -s main.py
# 5 11
```
