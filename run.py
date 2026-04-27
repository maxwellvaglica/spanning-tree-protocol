#!/usr/bin/env python3
"""Single-shot driver for an STP convergence run.

Usage::

    python run.py <topology_module>

For example::

    python run.py simple_loop_topo

The ``.py`` extension should be omitted: the topology module is imported
by name from the ``topologies/`` package. The converged spanning tree is
written to ``<topology_module>.log``.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "topologies"))

from topology import Topology  # noqa: E402

PYTHON_VERSION = (3, 11)


def main(argv: list) -> int:
    if sys.version_info < PYTHON_VERSION:
        print(
            f"Warning: please use at least Python "
            f"{PYTHON_VERSION[0]}.{PYTHON_VERSION[1]}.x"
        )
        return 1

    if len(argv) != 2:
        print("Syntax:")
        print("    python run.py <topology_module>")
        return 1

    topology_module = argv[1]
    if topology_module.endswith(".py"):
        topology_module = topology_module[:-3]
        print("Removing the trailing '.py' from the topology argument...")

    topo = Topology(topology_module)
    topo.run_spanning_tree()
    topo.log_spanning_tree(f"{topology_module}.log")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
