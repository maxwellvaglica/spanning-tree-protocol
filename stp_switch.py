"""Base class for switches participating in the Spanning Tree Protocol.

Concrete switches subclass :class:`StpSwitch` and override
:meth:`process_message` and :meth:`generate_logstring`. The base class
provides the boilerplate for sending the initial round of advertisements,
delegating message delivery to the surrounding topology, and verifying
that the topology is well-formed (every link has a backlink).
"""

from __future__ import annotations

from message import Message


class StpSwitch:
    """Abstract participant in a spanning-tree convergence simulation."""

    def __init__(self, idNum: int, topolink, neighbors: list) -> None:
        """
        Parameters
        ----------
        idNum:
            The switch's unique numeric ID. The lowest ID in the topology
            wins root election and breaks all ties.
        topolink:
            A back-pointer to the surrounding :class:`Topology` object,
            used purely for inter-switch message delivery.
        neighbors:
            The list of IDs of switches that are directly connected.
        """
        self.switchID = idNum
        self.topology = topolink
        self.links = neighbors

    def verify_neighbors(self) -> None:
        """Raise if any neighbor is missing the reciprocal link back to me."""
        for neighbor in self.links:
            if self.switchID not in self.topology.switches[neighbor].links:
                raise Exception(
                    f"{neighbor} does not have link to {self.switchID}"
                )

    def send_initial_messages(self) -> None:
        """Round-zero broadcast: every switch claims to *be* the root."""
        for destinationID in self.links:
            self.send_message(
                Message(
                    self.switchID,
                    0,
                    self.switchID,
                    destinationID,
                    False,
                    self.topology.ttl_limit,
                )
            )

    def send_message(self, message: Message) -> None:
        """Hand a message off to the topology for delivery."""
        self.topology.send_message(message)

    def __str__(self) -> str:
        return f"Switch<switchID: {self.switchID}, links: {self.links}>"
