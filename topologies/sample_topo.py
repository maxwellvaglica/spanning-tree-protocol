"""Smallest meaningful topology — a 3-switch line::

    1 --- 2 --- 3

The protocol's correct behaviour here is to do nothing: there are no
loops, every link is part of the tree.
"""

topo = {
    1: [2],
    2: [1, 3],
    3: [2],
}
ttl_limit = 2
drops: list = []
