# =============================================================================
# simulation/traffic.py -- Packet-flow simulation with self-healing
# =============================================================================
"""
Simulates sending a "packet" from a source node to a destination node.

Key behaviour
-------------
* Computes the shortest path using the chosen algorithm.
* Walks the path hop-by-hop, printing each hop.
* **Self-healing**: if a failure is detected mid-transit (or before),
  the system automatically recomputes the route and continues delivery.
* Reports latency (total path cost) before and after rerouting for
  performance comparison.
"""

from __future__ import annotations

import time
from typing import Optional

from network.graph import NetworkGraph
from network.routing import dijkstra, bellman_ford, astar, PathResult
from utils.logger import get_logger

logger = get_logger("Traffic")

# Map user-friendly names to algorithm functions
ALGORITHMS = {
    "dijkstra": dijkstra,
    "bellman_ford": bellman_ford,
    "astar": astar,
}


def _find_path(
    graph: NetworkGraph, src: str, dst: str, algorithm: str = "dijkstra"
) -> PathResult:
    """Wrapper that dispatches to the chosen algorithm."""
    algo_fn = ALGORITHMS.get(algorithm, dijkstra)
    return algo_fn(graph, src, dst)


def send_packet(
    graph: NetworkGraph,
    src: str,
    dst: str,
    algorithm: str = "dijkstra",
) -> bool:
    """
    Simulate a packet travelling from *src* to *dst*.

    Steps
    -----
    1. Compute initial shortest path.
    2. Walk the path hop-by-hop.
    3. At each hop, check if the next link/node is still alive.
       - If not -> **self-heal**: recompute path from the current node.
    4. Print summary with original and (possibly rerouted) paths.

    Returns True if the packet was delivered, False otherwise.
    """
    print(f"\n{'='*60}")
    print(f"  [PACKET] SENDING:  {src}  -->  {dst}  (algo={algorithm})")
    print(f"{'='*60}")

    # Step 1 -- Initial path computation
    result = _find_path(graph, src, dst, algorithm)
    if result is None:
        print(f"  [FAIL] No path available from {src} to {dst}.")
        return False

    original_cost, original_path = result
    print(f"  Original path : {' -> '.join(original_path)}  (cost={original_cost})")

    # Step 2 -- Walk hop-by-hop
    current = src
    traversed = [current]
    total_cost = 0.0
    rerouted = False

    while current != dst:
        # Figure out where we *should* go next on the current best path
        current_result = _find_path(graph, current, dst, algorithm)
        if current_result is None:
            print(f"  [FAIL] Packet STUCK at {current} -- no route to {dst}!")
            logger.error(f"Packet stuck at {current}, no route to {dst}.")
            return False

        _, path_from_here = current_result
        if len(path_from_here) < 2:
            # Already at destination
            break

        next_hop = path_from_here[1]

        # Check if the next hop is reachable (self-healing check)
        neighbours = graph.get_active_neighbours(current)
        if next_hop not in neighbours:
            # Failure detected mid-transit!
            print(f"  [!] Failure detected at hop {current} -> {next_hop}!")
            print(f"  [HEAL] Self-healing: recomputing route from {current}...")
            rerouted = True
            # The next loop iteration will recompute via _find_path
            continue

        hop_cost = neighbours[next_hop]
        total_cost += hop_cost
        current = next_hop
        traversed.append(current)
        print(f"    Hop: {traversed[-2]} -> {current}  (link cost={hop_cost})")
        # Small delay for dramatic effect
        time.sleep(0.15)

    # Step 3 -- Summary
    print(f"\n  {'[REROUTED]' if rerouted else '[DELIVERED]'}  "
          f"{'->'.join(traversed)}  (total cost={total_cost})")
    if rerouted:
        print(f"  Original path was: {' -> '.join(original_path)} (cost={original_cost})")
        print(f"  Rerouted  path is: {' -> '.join(traversed)} (cost={total_cost})")
        if total_cost > original_cost:
            overhead = total_cost - original_cost
            print(f"  [TIME] Rerouting added {overhead} extra cost.")
        else:
            print(f"  [TIME] Rerouted path is equally or more efficient!")

    print(f"{'='*60}\n")
    return True
