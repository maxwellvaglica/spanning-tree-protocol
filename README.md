# Spanning Tree Protocol Simulator

A discrete-event simulator for the **Spanning Tree Protocol** (STP), the
distributed algorithm Layer-2 switches use to build a loop-free tree on
top of an arbitrary mesh. Switches converge purely by exchanging
control-plane advertisements with their direct neighbors — there is no
global view of the network, no central coordinator, and no shared clock.

## What this project demonstrates

- **Distributed convergence on a graph** — every switch maintains only its
  own view of the network and reaches global agreement via local message
  passing.
- **Lowest-ID root election with deterministic tiebreaking** — when two
  paths to the root have equal cost, the switch with the lower ID wins.
- **Mid-run topology change** — every topology fixture supports a
  ``drops`` list. After the first round of TTL-zero messages we simulate
  one or more switch failures and watch the network re-converge on a new
  tree without losing the messages already in flight.
- **TTL-bounded messaging** — each control message carries a TTL that is
  decremented on every forward, which keeps the simulator deterministic
  and gives us a clean termination criterion.

## How a switch decides

When a message arrives, each switch makes three decisions in order:

1. **Root update.** If the advertised root has a *lower* ID than my
   current best guess, adopt it: update my distance-to-root, set the
   sender as my new root-neighbor, and remember the link as part of the
   tree.
2. **Tree-edge update.** If the message says "the path to the root passes
   *through* you", consider adding the sender's link to my active set.
   Add it only if doing so yields an equal-or-better path with a
   lower-ID-wins tiebreak. If the message says the path *does not* pass
   through me, prune the link.
3. **Re-broadcast.** If anything changed, advertise the updated state to
   *every* neighbor (with TTL decremented), so the change can propagate
   outward.

The simulation halts when no switch has anything more to say.

## Project Layout

```
spanning-tree-protocol/
├── message.py              # Control-plane Message record + validation
├── stp_switch.py           # Abstract switch + topology-mediated send_message
├── switch.py               # Concrete STP state machine
├── topology.py             # Loader, FIFO scheduler, drop-and-restart logic
├── run.py                  # CLI driver
├── topologies/
│   ├── sample_topo.py        (3 nodes — the trivial line)
│   ├── simple_loop_topo.py   (4 nodes — the smallest non-trivial cycle)
│   ├── tail_topo.py          (cycle + tail; demonstrates failure recovery)
│   ├── no_loop_topo.py       (already a tree; failure recovery on a tree)
│   └── complex_loop_topo.py  (13 nodes, multiple cycles, 2 dropped switches)
└── .gitignore
```

## Running

```bash
python run.py simple_loop_topo
cat simple_loop_topo.log
```

Output for the simple-loop fixture:

```
1 - 2, 1 - 3
2 - 1, 2 - 4
3 - 1
4 - 2
```

The original network had four nodes connected in a square (1–2, 1–3,
2–4, 3–4). Switch 1 wins root election (lowest ID). The redundant 3–4
link is correctly pruned, leaving a depth-1 tree.

## Topology Fixture Format

Each topology is a small Python module:

```python
topo = {
    1: [2, 5],
    2: [1, 3, 6],
    # ...
}
ttl_limit = 6     # max hops a control message can travel
drops = [3, 7]    # switches removed after the first round of TTL-zero msgs
```

## Convergence Output Format

Every switch prints its own view of the converged tree as a comma-separated
list of `id - neighbor` pairs. The link to a switch's *root-neighbor* is
always reported; for every other tree edge the **lower-ID endpoint** is
the canonical reporter, which keeps the log file deterministic regardless
of message-arrival order.

## Notes

- Python ≥ 3.11 (the code uses PEP 604 union syntax). Lower versions can
  run it after substituting ``Optional[int]`` for ``int | None``.
- No third-party dependencies.
