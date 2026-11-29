
import config

from network import WirelessSensorNetwork
from protocols.smac import SMACProtocol
from protocols.csma_ca import CSMACAProtocol

from simulation import run_discrete_event_simulation

from metrics.performance import (
    calculate_metrics,
    display_metrics
)

from visualization.plots import plot_comparison


def run_simulation(protocol_name):
    """Run simulation for one MAC protocol."""

    print("\n================================")
    print("Starting", protocol_name)
    print("================================")

    # Create a fresh sensor network.
    network = WirelessSensorNetwork()

    # Select MAC protocol.
    if protocol_name == "S-MAC":
        protocol = SMACProtocol()
    else:
        protocol = CSMACAProtocol()

    # Run the discrete-event simulation.
    run_discrete_event_simulation(
        network,
        protocol,
        protocol_name
    )

    # Calculate performance metrics.
    metrics = calculate_metrics(
        network,
        config.SIMULATION_TIME
    )

    # Display results.
    display_metrics(metrics, protocol_name)

    # Display protocol statistics.
    protocol.display_statistics()

    return metrics


def main():
    """Run both protocols and compare their performance."""

    print("\n========================================")
    print(" WSN MAC PROTOCOL SIMULATOR")
    print("========================================")

    print("Sensor Nodes:", config.NUM_NODES)
    print("Topology:", config.TOPOLOGY)
    print("Simulation Time:", config.SIMULATION_TIME)

    # Run S-MAC simulation.
    smac_metrics = run_simulation("S-MAC")

    # Run CSMA/CA simulation.
    csma_metrics = run_simulation("CSMA/CA")

    # Compare performance.
    print("\n========================================")
    print(" FINAL PERFORMANCE COMPARISON")
    print("========================================")

    print(
        f"{'Metric':<25}"
        f"{'S-MAC':<18}"
        f"{'CSMA/CA':<18}"
    )

    print("-" * 61)

    comparison = [
        ("Throughput (Kbps)", "throughput"),
        ("Latency (seconds)", "average_latency"),
        ("PDR (%)", "pdr"),
        ("Energy (Joules)", "total_energy")
    ]

    for label, key in comparison:

        print(
            f"{label:<25}"
            f"{smac_metrics[key]:<18.6f}"
            f"{csma_metrics[key]:<18.6f}"
        )

    # Generate comparison graphs.
    plot_comparison(
        smac_metrics,
        csma_metrics,
        config.RESULTS_DIR
    )

    print("\n========================================")
    print(" SIMULATION COMPLETED SUCCESSFULLY")
    print("========================================")


if __name__ == "__main__":
    main()
