
import os
import matplotlib.pyplot as plt


def plot_comparison(smac_metrics, csma_metrics, output_dir="results"):
    """Generate four performance comparison graphs."""

    os.makedirs(output_dir, exist_ok=True)

    protocols = ["S-MAC", "CSMA/CA"]

    # Graph 1: Throughput
    throughput = [
        smac_metrics["throughput"],
        csma_metrics["throughput"]
    ]

    plt.figure(figsize=(8, 5))
    plt.bar(protocols, throughput)
    plt.title("Throughput Comparison")
    plt.xlabel("MAC Protocol")
    plt.ylabel("Throughput (Kbps)")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "throughput.png"))
    plt.close()

    # Graph 2: Average Latency
    latency = [
        smac_metrics["average_latency"],
        csma_metrics["average_latency"]
    ]

    plt.figure(figsize=(8, 5))
    plt.bar(protocols, latency)
    plt.title("Average Latency Comparison")
    plt.xlabel("MAC Protocol")
    plt.ylabel("Latency (Seconds)")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "latency.png"))
    plt.close()

    # Graph 3: Packet Delivery Ratio
    pdr = [
        smac_metrics["pdr"],
        csma_metrics["pdr"]
    ]

    plt.figure(figsize=(8, 5))
    plt.bar(protocols, pdr)
    plt.title("Packet Delivery Ratio Comparison")
    plt.xlabel("MAC Protocol")
    plt.ylabel("PDR (%)")
    plt.ylim(0, 100)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "pdr.png"))
    plt.close()

    # Graph 4: Energy Consumption
    energy = [
        smac_metrics["total_energy"],
        csma_metrics["total_energy"]
    ]

    plt.figure(figsize=(8, 5))
    plt.bar(protocols, energy)
    plt.title("Energy Consumption Comparison")
    plt.xlabel("MAC Protocol")
    plt.ylabel("Energy (Joules)")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "energy.png"))
    plt.close()

    print("\n================================")
    print(" GRAPHS GENERATED SUCCESSFULLY")
    print("================================")

    print("1. results/throughput.png")
    print("2. results/latency.png")
    print("3. results/pdr.png")
    print("4. results/energy.png")
