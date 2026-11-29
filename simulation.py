
import heapq
import itertools
import config


def run_discrete_event_simulation(network, protocol, protocol_name):
    """Run a complete event-driven simulation for one MAC protocol."""

    event_queue = []
    counter = itertools.count()

    current_time = 0.0
    channel_busy_until = 0.0

    # Initialize common statistics for both protocols.
    if not hasattr(protocol, "total_dropped"):
        protocol.total_dropped = 0

    if not hasattr(protocol, "total_retries"):
        protocol.total_retries = 0

    if not hasattr(protocol, "total_collisions"):
        protocol.total_collisions = 0

    def schedule(time, event_type, node_id, packet=None):
        """Schedule an event within simulation time."""

        if time <= config.SIMULATION_TIME:
            heapq.heappush(
                event_queue,
                (time, next(counter), event_type, node_id, packet)
            )
            return True

        return False

    def drop_packet(node_id):
        """Record a dropped packet."""

        protocol.total_dropped += 1
        network.nodes[node_id - 1].packets_dropped += 1

    def schedule_retry(node_id, packet, retry_time):
        """Schedule a retry or drop when simulation time is over."""

        if not schedule(
            retry_time,
            "ATTEMPT",
            node_id,
            packet
        ):
            drop_packet(node_id)

    # Generate the first packet for every sensor at time zero.
    for node in network.nodes:
        schedule(0.0, "GENERATE", node.node_id)

    while event_queue:

        current_time = event_queue[0][0]

        if current_time > config.SIMULATION_TIME:
            break

        # Collect all events having the same timestamp.
        batch = []

        while event_queue and event_queue[0][0] == current_time:
            batch.append(heapq.heappop(event_queue))

        # Process completed transmissions first.
        for _, _, event_type, node_id, packet in batch:

            if event_type == "COMPLETE":

                network.base_station.receive_packet(packet)

                network.nodes[node_id - 1].packets_delivered += 1

        # Generate new packets.
        for _, _, event_type, node_id, packet in batch:

            if event_type != "GENERATE":
                continue

            node = network.nodes[node_id - 1]

            if not node.is_alive:
                continue

            new_packet = node.generate_packet(
                sum(n.packets_generated for n in network.nodes) + 1,
                current_time
            )

            if new_packet is not None:

                new_packet.attempts = 0

                schedule(
                    current_time,
                    "ATTEMPT",
                    node_id,
                    new_packet
                )

            next_generation = (
                current_time + config.PACKET_GENERATION_INTERVAL
            )

            schedule(
                next_generation,
                "GENERATE",
                node_id
            )

        # Collect transmission attempts at this timestamp.
        attempts = [
            event for event in batch
            if event[2] == "ATTEMPT"
        ]

        if not attempts:
            continue

        # Check whether S-MAC nodes are awake and have enough
        # active time to complete the transmission.
        ready_attempts = []

        for _, _, _, node_id, packet in attempts:

            if protocol_name == "S-MAC":

                duration = (
                    packet.size_bytes * 8 / config.CHANNEL_BITRATE
                    + config.PROPAGATION_DELAY
                )

                cycle_position = (
                    current_time % protocol.cycle_time
                )

                remaining_active_time = (
                    protocol.active_time - cycle_position
                )

                if (
                    not protocol.is_awake(current_time)
                    or duration > remaining_active_time
                ):

                    # Move to the next active cycle.
                    next_time = (
                        (int(current_time // protocol.cycle_time) + 1)
                        * protocol.cycle_time
                    )

                    schedule_retry(
                        node_id,
                        packet,
                        next_time
                    )

                    continue

            ready_attempts.append((node_id, packet))

        if not ready_attempts:
            continue

        # If the channel is busy, defer transmission attempts.
        if current_time < channel_busy_until:

            for node_id, packet in ready_attempts:

                if packet.attempts >= config.MAX_RETRIES:
                    drop_packet(node_id)
                    continue

                packet.attempts += 1
                protocol.total_retries += 1

                if protocol_name == "CSMA/CA":

                    retry_time = protocol.calculate_retry_time(
                        channel_busy_until,
                        packet.attempts
                    )

                else:

                    retry_time = (
                        (int(channel_busy_until // protocol.cycle_time) + 1)
                        * protocol.cycle_time
                    )

                schedule_retry(
                    node_id,
                    packet,
                    retry_time
                )

            continue

        # Multiple simultaneous attempts cause a collision.
        if len(ready_attempts) > 1:

            duration = (
                config.PACKET_SIZE * 8 / config.CHANNEL_BITRATE
                + config.PROPAGATION_DELAY
            )

            channel_busy_until = current_time + duration

            if protocol_name == "CSMA/CA":
                protocol.total_collisions += 1

            else:
                protocol.total_failed_transmissions += 1

            for node_id, packet in ready_attempts:

                node = network.nodes[node_id - 1]

                if node.is_alive:
                    node.transmit_energy(packet.size_bytes)

                if packet.attempts >= config.MAX_RETRIES:
                    drop_packet(node_id)
                    continue

                packet.attempts += 1
                protocol.total_retries += 1

                if protocol_name == "CSMA/CA":

                    retry_time = protocol.calculate_retry_time(
                        current_time,
                        packet.attempts
                    )

                else:

                    retry_time = (
                        (int(current_time // protocol.cycle_time) + 1)
                        * protocol.cycle_time
                    )

                schedule_retry(
                    node_id,
                    packet,
                    retry_time
                )

            continue

        # Only one node is attempting: transmission can proceed.
        node_id, packet = ready_attempts[0]

        node = network.nodes[node_id - 1]

        if not node.is_alive:
            drop_packet(node_id)
            continue

        required_energy = (
            packet.size_bytes * 8 * config.TX_ENERGY_PER_BIT
        )

        if node.energy < required_energy:
            drop_packet(node_id)
            continue

        duration = (
            packet.size_bytes * 8 / config.CHANNEL_BITRATE
            + config.PROPAGATION_DELAY
        )

        completion_time = current_time + duration

        # Do not start a packet that cannot finish within
        # the configured simulation period.
        if completion_time > config.SIMULATION_TIME:
            drop_packet(node_id)
            continue

        node.transmit_energy(packet.size_bytes)
        node.transmission_time = (
    getattr(node, "transmission_time", 0.0)
    + duration
)
        channel_busy_until = completion_time

        protocol.total_transmissions += 1

        packet.delivery_time = completion_time

        schedule(
            completion_time,
            "COMPLETE",
            node_id,
            packet
        )

    print(
        f"\n{protocol_name} event simulation finished."
        f"\nSimulation time: {config.SIMULATION_TIME} seconds"
        f"\nPackets delivered: {network.base_station.total_packets_received}"
        f"\nPackets dropped: {protocol.total_dropped}"
        f"\nCollisions: {protocol.total_collisions}"
    )
    

