"""Fastest shortest paths for up to 32 directed road networks.

Reads the single input file from the input directory (MAKEFUN_INPUT_DIR,
default /input) and writes one "<reachable> <distance sum>" line per map
to the matching file in the output directory (MAKEFUN_OUTPUT_DIR,
default /output).  With no input file it falls back to stdin/stdout.

Method: every integer is parsed in one C-level sweep and roads are
stored packed into single ints (target node shifted above the road
length) in per-node lists.  The solver then picks per map:

* every node a hub, or no roads at all: answered without building
  anything;
* dense maps with far more roads than node pairs: parallel roads are
  collapsed to the shortest one through a flat matrix first, so the
  search relaxes each ordered pair at most once;
* all-zero lengths: a plain stack walk counts the reachable nodes;
* tiny lengths (bitwise OR of all lengths at most 31, so every length
  is at most 31): Dial buckets -- a circular array of lists indexed by
  distance modulo (OR + 1), which always exceeds the largest length,
  so pending distances span less than one full turn of the array;
* anything else: one multi-source Dijkstra over the C heap
  implementation, heap entries packed as (distance, node) in a single
  int so comparisons never build tuples.

Whether lengths are tiny is decided without slowing the common case:
a sample of the first lengths is checked in C, and only when it looks
small does the build loop also accumulate the OR of every length.
Cyclic garbage collection is switched off; the program builds no
reference cycles and exits right after writing its answer.
"""

from os import environ, listdir
from _heapq import heappush, heappop
from gc import disable as _gc_disable

_gc_disable()

INF = 1 << 62


def solve(data):
    nums = list(map(int, data.split()))
    pos = 1
    lines = []
    push = heappush
    pop = heappop
    for _ in range(nums[0]):
        nodes, roads, hubs_count = nums[pos], nums[pos + 1], nums[pos + 2]
        pos += 3
        hubs = nums[pos:pos + hubs_count]
        pos += hubs_count
        stop = pos + 3 * roads
        if hubs_count == nodes:
            lines.append(f"{nodes} 0")
            pos = stop
            continue
        if roads == 0:
            lines.append(f"{hubs_count} 0")
            continue
        roads_from = [[] for _ in range(nodes)]
        if nodes * nodes * 2 < roads:
            shortest = [INF] * (nodes * nodes)
            lengths_or = 0
            for tail, head, length in zip(nums[pos:stop:3],
                                          nums[pos + 1:stop:3],
                                          nums[pos + 2:stop:3]):
                if tail != head:
                    slot = tail * nodes + head
                    if length < shortest[slot]:
                        shortest[slot] = length
                lengths_or |= length
            for tail in range(nodes):
                row = shortest[tail * nodes:(tail + 1) * nodes]
                roads_from[tail] = [head << 20 | length
                                    for head, length in enumerate(row)
                                    if length != INF]
        elif max(nums[pos + 2:pos + 194:3]) > 31:
            lengths_or = 32
            for tail, head, length in zip(nums[pos:stop:3],
                                          nums[pos + 1:stop:3],
                                          nums[pos + 2:stop:3]):
                roads_from[tail].append(head << 20 | length)
        else:
            lengths_or = 0
            for tail, head, length in zip(nums[pos:stop:3],
                                          nums[pos + 1:stop:3],
                                          nums[pos + 2:stop:3]):
                roads_from[tail].append(head << 20 | length)
                lengths_or |= length
        pos = stop
        dist = [INF] * nodes
        reached = 0
        total = 0
        if lengths_or == 0:
            stack = []
            for hub in hubs:
                dist[hub] = 0
                stack.append(hub)
            while stack:
                node = stack.pop()
                reached += 1
                for packed in roads_from[node]:
                    nxt = packed >> 20
                    if dist[nxt] == INF:
                        dist[nxt] = 0
                        stack.append(nxt)
        elif lengths_or <= 31:
            width = lengths_or + 1
            buckets = [[] for _ in range(width)]
            for hub in hubs:
                dist[hub] = 0
                buckets[0].append(hub)
            here = 0
            pending = hubs_count
            slot = 0
            while pending:
                bucket = buckets[slot]
                while bucket:
                    node = bucket.pop()
                    pending -= 1
                    if dist[node] != here:
                        continue
                    reached += 1
                    total += here
                    for packed in roads_from[node]:
                        nxt = packed >> 20
                        length = packed & 1048575
                        cand = here + length
                        if cand < dist[nxt]:
                            dist[nxt] = cand
                            target = slot + length
                            if target >= width:
                                target -= width
                            buckets[target].append(nxt)
                            pending += 1
                if reached == nodes:
                    break
                here += 1
                slot += 1
                if slot == width:
                    slot = 0
        else:
            heap = []
            for hub in hubs:
                dist[hub] = 0
                heap.append(hub)
            while heap:
                entry = pop(heap)
                here = entry >> 13
                node = entry & 8191
                if here != dist[node]:
                    continue
                reached += 1
                total += here
                if reached == nodes:
                    break
                for packed in roads_from[node]:
                    nxt = packed >> 20
                    cand = here + (packed & 1048575)
                    if cand < dist[nxt]:
                        dist[nxt] = cand
                        push(heap, cand << 13 | nxt)
        lines.append(f"{reached} {total}")
    return "\n".join(lines) + "\n"


def main():
    in_dir = environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = listdir(in_dir)
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(in_dir + "/" + name, "rb") as handle:
            answer = solve(handle.read())
        with open(out_dir + "/" + name[:-3] + ".out", "w") as handle:
            handle.write(answer)
    else:
        from sys import stdin, stdout
        stdout.write(solve(stdin.buffer.read()))


main()
