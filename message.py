"""STP control-plane message exchanged between adjacent switches.

Each :class:`Message` is a small immutable record describing one switch's
current view of the network: who it believes the root is, how far away
the root is, who it received the advertisement from, and whether the
shortest path to the root passes *through* the destination switch.

A time-to-live (``ttl``) value bounds the number of hops a message can
travel; this is what makes the simulator deterministic and gives us a
clean way to detect convergence (and to model dropped switches).
"""

from __future__ import annotations


class Message:
    """One control-plane message between two adjacent switches."""

    __slots__ = ("root", "distance", "origin", "destination", "pathThrough", "ttl")

    def __init__(
        self,
        claimedRoot: int,
        distanceToRoot: int,
        originID: int,
        destinationID: int,
        pathThrough: bool,
        ttl: int = 5,
    ) -> None:
        """
        Parameters
        ----------
        claimedRoot:
            The ID of the switch that the origin currently believes is the root.
        distanceToRoot:
            The origin's current shortest-path distance to the claimed root.
        originID:
            The ID of the sending switch.
        destinationID:
            The ID of the receiving switch.
        pathThrough:
            ``True`` if the origin's path to the claimed root passes through
            the destination — i.e. the destination is the origin's next-hop
            toward the root.
        ttl:
            Hops remaining before this message is dropped.
        """
        self.root = claimedRoot
        self.distance = distanceToRoot
        self.origin = originID
        self.destination = destinationID
        self.pathThrough = pathThrough
        self.ttl = ttl

    def verify_message(self) -> bool:
        """Return ``True`` if every field has the expected type."""
        if self.pathThrough is not True and self.pathThrough is not False:
            return False
        if not all(
            isinstance(x, int)
            for x in (self.root, self.distance, self.origin, self.destination, self.ttl)
        ):
            return False
        return True

    def __str__(self) -> str:
        return (
            f"Message<root: {self.root}, distance: {self.distance}, "
            f"origin: {self.origin}, destination: {self.destination}, "
            f"pathThrough: {self.pathThrough}, ttl: {self.ttl}>"
        )
