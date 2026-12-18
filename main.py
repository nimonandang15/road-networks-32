"""Fastest shortest paths for up to 32 directed road networks.

Reads the single input file from the input directory (MAKEFUN_INPUT_DIR,
default /input) and writes one "<reachable> <distance sum>" line per map
to the matching file in the output directory (MAKEFUN_OUTPUT_DIR,
default /output).  With no input file it falls back to stdin/stdout.

Method: every integer is parsed in one C-level sweep, roads are stored
packed into single ints (target node shifted above the road length) in
per-node lists, and one multi-source Dijkstra per map runs over the C
heap implementation with heap entries packed as (distance, node) in a
single int, so comparisons never build tuples.
"""

from os import environ, listdir
from _heapq import heappush, heappop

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
        roads_from = [[] for _ in range(nodes)]
        for tail, head, length in zip(nums[pos:stop:3],
                                      nums[pos + 1:stop:3],
                                      nums[pos + 2:stop:3]):
            roads_from[tail].append(head << 20 | length)
        pos = stop
        dist = [INF] * nodes
        heap = []
        for hub in hubs:
            dist[hub] = 0
            heap.append(hub)
        reached = 0
        total = 0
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
