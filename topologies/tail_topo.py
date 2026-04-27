"""Topology containing a single cycle plus a long tail::

    2 --- 7
    |     |
    3 --- 5 --- 9 --- 11 --- 1

Switch 2 is dropped after round 0, breaking the cycle and forcing the
tail to re-converge as a simple path.
"""

topo = {
    1: [11],
    2: [3, 7],
    3: [2, 5],
    5: [3, 7, 9],
    7: [2, 5],
    9: [5, 11],
    11: [1, 9],
}
ttl_limit = 5
drops = [2]
