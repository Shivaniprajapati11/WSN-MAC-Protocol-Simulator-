
import config

class SMACProtocol:
    """Simplified Sensor-MAC protocol."""

    def __init__(self):

        self.active_time = config.S_MAC_ACTIVE_TIME
        self.sleep_time = config.S_MAC_SLEEP_TIME

        self.cycle_time = self.active_time + self.sleep_time

        self.total_transmissions = 0
        self.total_failed_transmissions = 0

    def is_awake(self, current_time):
        """Check whether a sensor node is in active mode."""

        cycle_position = current_time % self.cycle_time

        return cycle_position < self.active_time

    def get_next_active_time(self, current_time):
        """Find the next active period."""

        if self.is_awake(current_time):
            return current_time

        cycle_number = int(current_time // self.cycle_time)

        return (cycle_number + 1) * self.cycle_time

    def get_transmission_duration(self, packet):
        """Calculate packet transmission duration."""

        packet_bits = packet.size_bytes * 8

        duration = packet_bits / config.CHANNEL_BITRATE

        return duration + config.PROPAGATION_DELAY

    def can_transmit(self, node, packet, current_time):
        """Check whether transmission is possible."""

        if not node.is_alive:
            return False

        if not self.is_awake(current_time):
            return False

        duration = self.get_transmission_duration(packet)

        cycle_position = current_time % self.cycle_time

        remaining_active_time = (
            self.active_time - cycle_position
        )

        if duration > remaining_active_time:
            return False

        required_energy = (
            packet.size_bytes * 8 * config.TX_ENERGY_PER_BIT
        )

        if node.energy < required_energy:
            return False

        return True

    def transmit_packet(
        self, node, packet, base_station, current_time
    ):
        """Transmit a packet during the active period."""

        if not self.can_transmit(node, packet, current_time):

            self.total_failed_transmissions += 1

            return False

        duration = self.get_transmission_duration(packet)

        # Consume transmission energy
        node.transmit_energy(packet.size_bytes)

        # Record packet delivery time
        packet.delivery_time = current_time + duration

        # Deliver packet to base station
        base_station.receive_packet(packet)

        node.packets_delivered += 1

        self.total_transmissions += 1

        return True

    def display_statistics(self):
        """Display S-MAC protocol statistics."""

        print("\n================================")
        print(" S-MAC PROTOCOL STATISTICS")
        print("================================")

        print("Active Time:", self.active_time)
        print("Sleep Time:", self.sleep_time)
        print("Duty Cycle:",
              round(self.active_time / self.cycle_time * 100, 2),
              "%")

        print("Successful Transmissions:",
              self.total_transmissions)

        print("Failed Transmission Attempts:",
              self.total_failed_transmissions)
