
# Wireless Sensor Network MAC Protocol Simulator

## Project Overview

This project implements a Discrete Event Simulator for a Wireless Sensor Network (WSN).

It simulates and compares two MAC protocols:

1. S-MAC (Sensor Medium Access Control)
2. Unslotted CSMA/CA (Carrier Sense Multiple Access with Collision Avoidance)

The simulator models sensor nodes competing for wireless channel access and evaluates network performance.

## Features

- 20 sensor nodes
- Star network topology
- Discrete event simulation
- S-MAC duty cycling
- CSMA/CA random backoff
- Packet transmission and collision handling
- Packet retransmission
- Throughput calculation
- Average latency calculation
- Packet Delivery Ratio (PDR)
- Energy consumption calculation
- Performance comparison graphs

## Technologies Used

- Python
- NumPy
- Matplotlib
- Pytest

## Project Structure

```text
WSN-MAC-Protocol-Simulator/
├── main.py
├── simulation.py
├── config.py
├── network.py
├── events.py
├── protocols/
├── metrics/
├── visualization/
├── results/
├── tests/
├── requirements.txt
└── README.md
```

## Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Project

```bash
python main.py
```

## Run Tests

```bash
pytest -v
```

## Performance Metrics

The simulator evaluates:

- Throughput (Kbps)
- Average Latency (Seconds)
- Packet Delivery Ratio (%)
- Energy Consumption (Joules)

## Output

The simulator generates comparison graphs inside the results folder:

- throughput.png
- latency.png
- pdr.png
- energy.png

## Project Objective

The main objective is to compare the performance of S-MAC and unslotted CSMA/CA protocols in a wireless sensor network using discrete event simulation.

## Author

BSc Computer Science Project
