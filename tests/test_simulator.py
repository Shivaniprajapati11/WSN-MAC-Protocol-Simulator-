import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

import config

from network import WirelessSensorNetwork
from protocols.smac import SMACProtocol
from metrics.performance import calculate_metrics


def test_network_has_20_nodes():
    network = WirelessSensorNetwork()
    assert len(network.nodes) == 20


def test_smac_duty_cycle():
    protocol = SMACProtocol()

    assert protocol.is_awake(0.0)
    assert not protocol.is_awake(0.75)


def test_simulation_configuration():
    assert config.NUM_NODES == 20
    assert config.SIMULATION_TIME > 0


def test_metrics_calculation():
    network = WirelessSensorNetwork()

    metrics = calculate_metrics(
        network,
        config.SIMULATION_TIME
    )

    assert metrics["total_sent"] == 0
    assert metrics["total_delivered"] == 0
    assert metrics["pdr"] == 0
    assert metrics["throughput"] == 0