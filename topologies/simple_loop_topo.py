"""Simple single-loop topology (4 switches, 1 cycle)::

    1 --- 2
    |     |
    |     |
    3 --- 4

The unique spanning tree is rooted at switch 1; the link 3--4 must be
pruned to break the cycle.
"""

topo = {
    1: [2, 3],
    2: [1, 4],
    3: [1, 4],
    4: [2, 3],
}
ttl_limit = 2
drops: list = []
