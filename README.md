# 🔄 Self-Healing Network System

A Python-based simulation of a computer network that **automatically detects failures** and **dynamically reroutes traffic** using shortest-path algorithms — no manual intervention required.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)

---

## 🌟 Features

| Feature | Description |
|---|---|
| **Graph-based network** | Adjacency-list model with weighted, undirected edges |
| **3 routing algorithms** | Dijkstra (mandatory), Bellman-Ford, A* |
| **Failure simulation** | Manual or random node/link failures |
| **Self-healing** | Automatic path recomputation & rerouting on failure |
| **Traffic simulation** | Hop-by-hop packet walk with latency comparison |
| **Visualisation** | matplotlib + networkx graph with colour-coded nodes, edges, failures, and active paths |
| **Random network gen** | Quick demo networks with configurable size & density |
| **Logging** | All events written to `network.log` |

---

## 📁 Project Structure

```
self-healing-network/
├── main.py                  # CLI entry point (menu-driven)
├── requirements.txt         # Python dependencies
├── README.md                # This file
├── network/
│   ├── __init__.py
│   ├── graph.py             # NetworkGraph class (adjacency list)
│   ├── routing.py           # Dijkstra, Bellman-Ford, A*
│   └── failure.py           # Failure triggers & restoration
├── simulation/
│   ├── __init__.py
│   ├── traffic.py           # Packet simulation with self-healing
│   └── visualization.py     # matplotlib/networkx visualisation
└── utils/
    ├── __init__.py
    └── logger.py            # Centralised logging setup
```

---

## 🚀 Setup Instructions

### 1. Prerequisites

* **Python 3.9+** installed ([python.org](https://python.org))
* **pip** (comes with Python)

### 2. Clone / Copy the Project

Place the `self-healing-network/` folder anywhere on your machine.

### 3. Create a Virtual Environment (recommended)

Open a terminal **inside** the project folder:

```bash
cd path\to\self-healing-network

# Create venv
python -m venv venv

# Activate it  (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Or (Windows CMD)
venv\Scripts\activate.bat
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Project

```bash
python main.py
```

You'll see an interactive menu — follow the prompts!

---

## 🎮 Quick Demo Walkthrough

### Step 1 — Create the sample network

```
Enter choice: 1
```

This builds a 7-router topology (R1–R7) with 8 links.

### Step 2 — Send a packet

```
Enter choice: 8
Source node     : R1
Destination node: R6
Choose algorithm: dijkstra
```

Output shows the shortest path and hop-by-hop traversal.

### Step 3 — Simulate a failure

```
Enter choice: 6
Failure options:
  1. Fail a specific node
Node to fail: R5
```

### Step 4 — Send the same packet again

```
Enter choice: 8
Source node     : R1
Destination node: R6
Choose algorithm: dijkstra
```

The system **automatically reroutes** around the failed node and shows:
* Original path
* Rerouted path
* Cost difference

### Step 5 — Visualise

```
Enter choice: 10
Highlight a path? y
Source node     : R1
Destination node: R6
```

A matplotlib window opens showing the graph with colour-coded nodes, edges, and the active path.

### Step 6 — Restore all and visualise again

```
Enter choice: 7
Restore options:
  3. Restore ALL failures
```

---

## 🔬 Sample Output

```
============================================================
  📦 SENDING PACKET:  R1  ➜  R6  (algo=dijkstra)
============================================================
  Original path : R1 → R2 → R5 → R6  (cost=4.0)
    Hop: R1 → R2  (link cost=2)
    Hop: R2 → R5  (link cost=1)
    Hop: R5 → R6  (link cost=1)

  ✅ DELIVERED  R1→R2→R5→R6  (total cost=4.0)
============================================================
```

After failing R5:

```
============================================================
  📦 SENDING PACKET:  R1  ➜  R6  (algo=dijkstra)
============================================================
  Original path : R1 → R2 → R3 → R6  (cost=7.0)
    Hop: R1 → R2  (link cost=2)
    Hop: R2 → R3  (link cost=3)
    Hop: R3 → R6  (link cost=2)

  ✅ DELIVERED  R1→R2→R3→R6  (total cost=7.0)
============================================================
```

---

## 🧠 How It Works (Beginner-Friendly)

### Network as a Graph
The network is stored as an **adjacency list** — a dictionary where each router maps to its neighbours and the cost (latency) of each link.

### Routing
When you send a packet, Dijkstra's algorithm finds the **cheapest path** from source to destination by greedily expanding the closest unvisited node.

### Failure Detection
Failed nodes/edges are recorded in sets. The routing algorithms simply skip them when looking for neighbours.

### Self-Healing
During hop-by-hop packet delivery, the system checks if the next hop is still alive. If not, it **recomputes the route from the current position** — this is the "self-healing" part. No human needs to intervene.

---

## 📝 Logging

All events are logged to **`network.log`** (in the project root) with timestamps. You can inspect it to see every node addition, failure, route computation, and restoration.

---

## 📜 License

This project is for educational purposes. Feel free to modify and share.
