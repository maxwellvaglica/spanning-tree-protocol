"""Concrete Spanning Tree Protocol switch.

Each switch maintains a small amount of state:

- ``claimed_root``    : its current best guess at who the root of the tree is,
- ``distance_to_root``: the shortest-path distance to that root,
- ``root_neighbor``   : its next-hop toward the root, and
- ``active_links``    : the subset of incident edges that are part of the tree.

When a switch receives a message advertising a *better* (lower-ID) root, it
updates its state and rebroadcasts. Otherwise, it uses the message's
``pathThrough`` flag to decide whether the sender's link to itself is part
of the tree or should be pruned.

The bidirectional reporting convention is intentional: switches report
links from their own perspective so that the converged log captures every
endpoint's view of the tree.
"""

from __future__ import annotations

from message import Message
from stp_switch import StpSwitch


class Switch(StpSwitch):
    """A switch participating in a distributed STP convergence run."""

    def __init__(self, idNum: int, topolink, neighbors: list) -> None:
        super().__init__(idNum, topolink, neighbors)
        self.claimed_root = idNum
        self.distance_to_root = 0
        self.root_neighbor: int | None = None
        self.active_links: set = set()

    def process_message(self, message: Message) -> None:
        updated = False

        better_root = message.root < self.claimed_root

        if better_root:
            self.claimed_root = message.root
            self.distance_to_root = message.distance + 1
            if self.root_neighbor in self.active_links:
                self.active_links.remove(self.root_neighbor)
            self.root_neighbor = message.origin
            self.active_links.add(message.origin)
            updated = True

        if message.origin != self.root_neighbor:
            if message.pathThrough:
                if self.distance_to_root < message.distance or (
                    self.distance_to_root == message.distance
                    and self.switchID < message.origin
                ):
                    self.active_links.add(message.origin)
                    updated = True
            elif message.origin in self.active_links:
                self.active_links.remove(message.origin)
                updated = True

        if updated:
            for neighbor in self.links:
                path_through = (
                    neighbor == self.root_neighbor
                    or self.distance_to_root < message.distance
                    or (
                        self.distance_to_root == message.distance
                        and self.switchID < neighbor
                    )
                )

                new_message = Message(
                    self.claimed_root,
                    self.distance_to_root,
                    self.switchID,
                    neighbor,
                    path_through,
                    message.ttl - 1,
                )
                if new_message.ttl > 0:
                    self.send_message(new_message)

    def generate_logstring(self) -> str:
        """Render this switch's view of the converged tree as ``"id - n1, id - n2, ..."``.

        The link to the switch's root-neighbor is always included; for any
        other active link, the lower-ID endpoint is the canonical reporter
        in order to keep the logfile deterministic.
        """
        reported_neighbors: list = []
        for neighbor in sorted(self.active_links):
            if self.root_neighbor == neighbor:
                reported_neighbors.append(neighbor)
            elif self.switchID < neighbor:
                reported_neighbors.append(neighbor)

        return ", ".join(
            f"{self.switchID} - {n}" for n in sorted(reported_neighbors)
        )
