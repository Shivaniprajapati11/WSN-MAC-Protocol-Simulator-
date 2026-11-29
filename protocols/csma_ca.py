
import random
import config

class CSMACAProtocol:
    """Unslotted CSMA/CA protocol."""

    def __init__(self, seed=config.RANDOM_SEED):

        self.random = random.Random(seed)

        self.min_backoff = config.CSMA_MIN_BACKOFF
        self.max_backoff = config.CSMA_MAX_BACKOFF

        self.max_retries = config.MAX_RETRIES

        self.total_transmissions = 0
        self.total_collisions = 0
        self.total_retries = 0
        self.total_dropped = 0

        self.channel_busy_until = 0.0

    def get_transmission_duration(self, packet):
        """Calculate packet transmission duration."""

        packet_bits = packet.size_bytes * 8

        return (
            packet_bits / config.CHANNEL_BITRATE
            + config.PROPAGATION_DELAY
        )

    def sense_channel(self, current_time):
        """Check whether wireless channel is free."""

        return current_time >= self.channel_busy_until

    def get_backoff_time(self):
        """Generate a random backoff duration."""

        return self.random.uniform(
            self.min_backoff,
            self.max_backoff
        )

    def transmit_packet(
        self,
        node,
        packet,
        base_station,
        current_time
    ):
        """Attempt packet transmission using CSMA/CA."""

        if not node.is_alive:
            self.total_dropped += 1
            return False

        attempt_time = current_time

        for attempt in range(self.max_retries + 1):

            # Carrier sensing
            if not self.sense_channel(attempt_time):

                self.total_retries += 1

                attempt_time = (
                    self.channel_busy_until
                    + self.get_backoff_time()
                )

            # Check channel again
            if not self.sense_channel(attempt_time):
                continue

            duration = self.get_transmission_duration(packet)

            # Check simulation-related energy
            required_energy = (
                packet.size_bytes
                * 8
                * config.TX_ENERGY_PER_BIT
            )

            if node.energy < required_energy:
                self.total_dropped += 1
                return False

            # Reserve channel
            self.channel_busy_until = (
                attempt_time + duration
            )

            # Consume transmission energy
            node.transmit_energy(packet.size_bytes)

            # Deliver packet
            packet.delivery_time = self.channel_busy_until

            base_station.receive_packet(packet)

            node.packets_delivered += 1

            self.total_transmissions += 1

            return True

        self.total_dropped += 1

        return False
    
    def calculate_retry_time(self, current_time, attempt):
        """Calculate random backoff time for retry."""

        backoff_window = (
            self.min_backoff * (2 ** attempt)
        )

        backoff_window = min(
            backoff_window,
            self.max_backoff
        )

        wait_time = self.random.uniform(
            0,
            backoff_window
        )

        return current_time + wait_time

    def should_retry(self, attempt):
        """Check whether another retry is allowed."""

        return attempt < self.max_retries

    def handle_failed_transmission(self, current_time, attempt):
        """Schedule retry or drop the packet."""

        if self.should_retry(attempt):

            self.total_retries += 1

            retry_time = self.calculate_retry_time(
                current_time,
                attempt
            )

            return retry_time

        self.total_dropped += 1

        return None


    def display_statistics(self):
        """Display CSMA/CA performance statistics."""

        print("\n================================")
        print(" CSMA/CA PROTOCOL STATISTICS")
        print("================================")

        print("Successful Transmissions:",
              self.total_transmissions)

        print("Total Retries:",
              self.total_retries)

        print("Total Collisions:",
              self.total_collisions)

        print("Dropped Packets:",
              self.total_dropped)


class WirelessChannel:
    """Detects overlapping wireless transmissions."""

    def __init__(self):

        self.transmissions = []
        self.total_collisions = 0

    def add_transmission(self, node, packet, start_time, duration):
        """Register a transmission on the wireless channel."""

        end_time = start_time + duration

        record = {
            "node_id": node.node_id,
            "packet": packet,
            "start": start_time,
            "end": end_time,
            "collided": False
        }

        # Check overlap with previous transmissions
        for previous in self.transmissions:

            overlap = (
                start_time < previous["end"]
                and end_time > previous["start"]
            )

            if overlap:

                if not previous["collided"]:
                    self.total_collisions += 1

                previous["collided"] = True
                record["collided"] = True

        self.transmissions.append(record)

        return record

    def resolve_transmissions(self, base_station):
        """Deliver packets that did not experience collisions."""

        delivered = 0
        dropped = 0

        for record in self.transmissions:

            if record["collided"]:

                dropped += 1

            else:

                packet = record["packet"]

                packet.delivery_time = record["end"]

                base_station.receive_packet(packet)

                record["node_delivered"] = True

                delivered += 1

        return delivered, dropped

    def display_statistics(self):
        """Display channel collision statistics."""

        print("\n================================")
        print(" WIRELESS CHANNEL STATISTICS")
        print("================================")

        print("Total Transmissions:",
              len(self.transmissions))

        print("Total Collisions:",
              self.total_collisions)
