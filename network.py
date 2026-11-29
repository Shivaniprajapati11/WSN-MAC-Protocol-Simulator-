
from dataclasses import dataclass
import config


@dataclass
class Packet:
    """Represents a data packet."""
    packet_id: int
    source_id: int
    creation_time: float
    size_bytes: int


class SensorNode:
    """Represents an individual wireless sensor node."""

    def __init__(self, node_id):
        self.node_id = node_id

        # Battery energy
        self.initial_energy = config.INITIAL_ENERGY
        self.energy = config.INITIAL_ENERGY

        # Packet statistics
        self.packets_generated = 0
        self.packets_delivered = 0
        self.packets_dropped = 0

        # Node status
        self.is_alive = True

    def generate_packet(self, packet_id, current_time):
        """Generate a new data packet."""

        if not self.is_alive:
            return None

        packet = Packet(
            packet_id=packet_id,
            source_id=self.node_id,
            creation_time=current_time,
            size_bytes=config.PACKET_SIZE
        )

        self.packets_generated += 1

        return packet

    def consume_energy(self, amount):
        """Consume battery energy."""

        actual_amount = min(self.energy, max(0.0, amount))
        self.energy -= actual_amount

        if self.energy <= 0:
            self.energy = 0.0
            self.is_alive = False

        return actual_amount

    def transmit_energy(self, packet_size):
        """Calculate energy used for transmission."""

        bits = packet_size * 8

        energy_used = (
            bits * config.TX_ENERGY_PER_BIT
        )

        return self.consume_energy(energy_used)

    def receive_energy(self, packet_size):
        """Calculate energy used for receiving."""

        bits = packet_size * 8

        energy_used = (
            bits * config.RX_ENERGY_PER_BIT
        )

        return self.consume_energy(energy_used)

    def idle_energy(self, duration):
        """Consume energy while node is idle."""

        return self.consume_energy(
            config.IDLE_ENERGY_PER_SECOND * duration
        )

    def sleep_energy(self, duration):
        """Consume energy while node is sleeping."""

        return self.consume_energy(
            config.SLEEP_ENERGY_PER_SECOND * duration
        )

    @property
    def energy_consumed(self):
        """Return total energy consumed by the node."""

        return self.initial_energy - self.energy


class BaseStation:
    """Central receiver in the star topology."""

    def __init__(self):
        self.received_packets = []

        self.total_packets_received = 0

    def receive_packet(self, packet):
        """Receive a successfully transmitted packet."""

        self.received_packets.append(packet)
        self.total_packets_received += 1


class WirelessSensorNetwork:
    """Creates and manages the complete sensor network."""

    def __init__(self, number_of_nodes=config.NUM_NODES):

        self.nodes = [
            SensorNode(node_id)
            for node_id in range(1, number_of_nodes + 1)
        ]

        self.base_station = BaseStation()

        self.topology = config.TOPOLOGY

    def display_network(self):
        """Display network information."""

        print("\n================================")
        print(" WIRELESS SENSOR NETWORK")
        print("================================")

        print("Topology:", self.topology)
        print("Total Sensor Nodes:", len(self.nodes))
        print("Base Station: 1")
        print("Initial Energy:", config.INITIAL_ENERGY, "J")

        print("\nSensor Nodes:")

        for node in self.nodes:
            print(
                f"Node {node.node_id}: "
                f"Energy = {node.energy:.2f} J"
            )

        print("\nNetwork created successfully!")
