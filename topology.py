"""Topology + scheduler driving a distributed STP simulation.

A topology is described by a small Python module exposing three symbols:

* ``topo``      — a ``dict[int, list[int]]`` adjacency list,
* ``ttl_limit`` — the TTL each control-plane message starts with, and
* ``drops``     — a list of switch IDs to drop *after* the first round of
  TTL-zero messages, used to demonstrate re-convergence under failure.

The scheduler drains a single shared message queue in FIFO order. Each
delivered message can produce zero or more reply messages, which are
appended to the back of the queue. The simulation terminates when the
queue empties.
"""

from __future__ import annotations

from message import Message
from switch import Switch


class Topology:
    """Owns every switch, the message queue, and the scheduler."""

    def __init__(self, conf_file: str) -> None:
        self.switches: dict = {}
        self.messages: list = []
        self.dropped_switches: list = []
        self.ttl_limit = 5
        self.drops: list = []
        self.drop_complete = False
        self.conf_topo: dict = {}
        self.import_conf(conf_file)

    def import_conf(self, conf_file: str) -> None:
        try:
            conf = __import__(conf_file)
            if hasattr(conf, "ttl_limit"):
                self.ttl_limit = conf.ttl_limit
            if hasattr(conf, "drops"):
                self.drops = conf.drops
                self.conf_topo = conf.topo
            for key in list(conf.topo.keys()):
                self.switches[key] = Switch(key, self, conf.topo[key])
            for key in list(self.switches.keys()):
                self.switches[key].verify_neighbors()
        except Exception:
            print(f"Error importing conf_file: {conf_file}")
            raise

    def send_message(self, message: Message) -> None:
        if not message.verify_message():
            print("Message is not properly formatted")
            return
        if message.destination in self.switches[message.origin].links:
            self.messages.append(message)
        elif (
            message.origin in self.dropped_switches
            or message.destination in self.dropped_switches
        ):
            pass
        else:
            print("Messages can only be sent to immediate neighbors")

    def restart_topology_messages(self) -> None:
        """Re-issue the round-zero advertisements (after a failure event)."""
        self.messages = []
        for switch in self.switches:
            self.switches[switch].send_initial_messages()

    def run_spanning_tree(self) -> None:
        """Drain the message queue, processing one message per iteration.

        The first time a TTL-zero message is delivered, every switch on
        ``self.drops`` is removed from the topology and the round-zero
        advertisements are re-issued — this models a switch failure event
        and lets us observe the network re-converging on a new tree.
        """
        self.restart_topology_messages()

        while len(self.messages) > 0:
            msg = self.messages.pop(0)
            self.switches[msg.destination].process_message(msg)
            if msg.ttl == 0 and not self.drop_complete:
                for switchId in self.drops:
                    self.drop_switch(switchId)
                self.drop_complete = True

    def drop_switch(self, switchId: int) -> None:
        if switchId not in self.dropped_switches:
            for key in self.switches:
                if switchId in self.conf_topo[key]:
                    self.conf_topo[key].remove(switchId)
                self.switches[key] = Switch(key, self, self.conf_topo[key])
            del self.switches[switchId]
            self.dropped_switches.append(switchId)
            self.restart_topology_messages()

    def log_spanning_tree(self, filename: str) -> None:
        """Write each surviving switch's view of the tree to ``filename``."""
        with open(filename, "w") as out:
            for switch in sorted(self.switches.keys()):
                entry = self.switches[switch].generate_logstring()
                if switch not in self.dropped_switches:
                    entry += "\n"
                out.write(entry)
