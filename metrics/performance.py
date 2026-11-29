
"""
Performance Metrics for Wireless Sensor Network.
Calculates throughput, latency, PDR and energy consumption.
"""


def calculate_metrics(network, simulation_time):

    nodes = network.nodes
    base_station = network.base_station

    total_sent = sum(
        node.packets_generated for node in nodes
    )

    total_delivered = base_station.total_packets_received

    # Packet Delivery Ratio
    pdr = (
        (total_delivered / total_sent) * 100
        if total_sent > 0 else 0.0
    )

    # Throughput in Kbps
    total_data_bits = sum(
        packet.size_bytes * 8
        for packet in base_station.received_packets
    )

    throughput = (
        (total_data_bits / simulation_time) / 1000
        if simulation_time > 0 else 0.0
    )

    # Average latency
    latencies = [
        packet.delivery_time - packet.creation_time
        for packet in base_station.received_packets
        if hasattr(packet, "delivery_time")
    ]

    average_latency = (
        sum(latencies) / len(latencies)
        if latencies else 0.0
    )

    # Total and average energy
    total_energy = sum(
        node.energy_consumed for node in nodes
    )

    average_energy = (
        total_energy / len(nodes)
        if nodes else 0.0
    )

    # Energy consumption of each sensor node
    node_energy = {
        f"Node {node.node_id}": round(
            node.energy_consumed, 6
        )
        for node in nodes
    }

    return {
        "total_sent": total_sent,
        "total_delivered": total_delivered,
        "pdr": pdr,
        "throughput": throughput,
        "average_latency": average_latency,
        "total_energy": total_energy,
        "average_energy": average_energy,
        "node_energy": node_energy
    }


def display_metrics(metrics, protocol_name):

    print("\n================================")
    print(f" {protocol_name} PERFORMANCE")
    print("================================")

    print("Packets Sent:", metrics["total_sent"])
    print("Packets Delivered:", metrics["total_delivered"])

    print(
        "Packet Delivery Ratio:",
        f"{metrics['pdr']:.2f}%"
    )

    print(
        "Throughput:",
        f"{metrics['throughput']:.4f} Kbps"
    )

    print(
        "Average Latency:",
        f"{metrics['average_latency']:.6f} seconds"
    )

    print(
        "Total Energy Consumption:",
        f"{metrics['total_energy']:.6f} Joules"
    )

    print(
        "Average Energy per Node:",
        f"{metrics['average_energy']:.6f} Joules"
    )

    print("\nEnergy Consumption Per Node:")

    for node, energy in metrics["node_energy"].items():
        print(f"{node}: {energy:.6f} Joules")
