# =============================================================================
# main.py -- CLI Menu-driven Entry Point
# =============================================================================
"""
Self-Healing Network System
============================
A menu-driven command-line interface that lets you:

  1. Create / load a sample network
  2. Add or remove nodes and edges
  3. Simulate node or link failures
  4. Send packets (with automatic self-healing reroute)
  5. Restore failures
  6. Generate a random network
  7. Visualise the current network state
  8. View the full topology

Run this file directly:  ``python main.py``
"""

from __future__ import annotations

import sys

from network.graph import NetworkGraph
from network.failure import (
    trigger_node_failure,
    trigger_edge_failure,
    random_node_failure,
    random_edge_failure,
    restore_node,
    restore_edge,
    restore_all,
)
from simulation.traffic import send_packet
from simulation.visualization import visualize
from utils.logger import get_logger

logger = get_logger("Main")

# -- Global network instance -------------------------------------------------
graph: NetworkGraph = NetworkGraph()


# -- Helper: print a divider -------------------------------------------------
def _banner(text: str) -> None:
    print(f"\n{'-'*60}")
    print(f"  {text}")
    print(f"{'-'*60}")


# -- Menu actions -------------------------------------------------------------

def action_create_sample_network() -> None:
    """Build a hard-coded demo network so the user can try features fast."""
    global graph
    graph = NetworkGraph()
    # Create a small topology:
    #
    #   R1 --2-- R2 --3-- R3
    #   |        |        |
    #   4        1        2
    #   |        |        |
    #   R4 --5-- R5 --1-- R6
    #            |
    #            3
    #            |
    #            R7
    edges = [
        ("R1", "R2", 2), ("R2", "R3", 3),
        ("R1", "R4", 4), ("R2", "R5", 1),
        ("R3", "R6", 2), ("R4", "R5", 5),
        ("R5", "R6", 1), ("R5", "R7", 3),
    ]
    for u, v, w in edges:
        graph.add_edge(u, v, w)
    print("\n  [OK] Sample network created with 7 routers and 8 links.")
    print(graph)


def action_add_node() -> None:
    name = input("  Enter node name: ").strip()
    if name:
        graph.add_node(name)


def action_remove_node() -> None:
    name = input("  Enter node name to remove: ").strip()
    if name:
        graph.remove_node(name)


def action_add_edge() -> None:
    u = input("  From node: ").strip()
    v = input("  To node  : ").strip()
    try:
        w = float(input("  Weight   : ").strip())
    except ValueError:
        print("  [ERROR] Invalid weight.")
        return
    graph.add_edge(u, v, w)


def action_remove_edge() -> None:
    u = input("  From node: ").strip()
    v = input("  To node  : ").strip()
    graph.remove_edge(u, v)


def action_simulate_failure() -> None:
    """Sub-menu for failure simulation."""
    print("\n  Failure options:")
    print("    1. Fail a specific node")
    print("    2. Fail a specific edge")
    print("    3. Random node failures")
    print("    4. Random edge failures")
    choice = input("  Choose [1-4]: ").strip()

    if choice == "1":
        node = input("  Node to fail: ").strip()
        trigger_node_failure(graph, node)
    elif choice == "2":
        u = input("  Edge from: ").strip()
        v = input("  Edge to  : ").strip()
        trigger_edge_failure(graph, u, v)
    elif choice == "3":
        try:
            p = float(input("  Failure probability (0-1, default 0.2): ").strip() or "0.2")
        except ValueError:
            p = 0.2
        random_node_failure(graph, p)
    elif choice == "4":
        try:
            p = float(input("  Failure probability (0-1, default 0.2): ").strip() or "0.2")
        except ValueError:
            p = 0.2
        random_edge_failure(graph, p)
    else:
        print("  [ERROR] Invalid option.")


def action_restore() -> None:
    """Sub-menu for restoring (healing) failures."""
    print("\n  Restore options:")
    print("    1. Restore a specific node")
    print("    2. Restore a specific edge")
    print("    3. Restore ALL failures")
    choice = input("  Choose [1-3]: ").strip()

    if choice == "1":
        node = input("  Node to restore: ").strip()
        restore_node(graph, node)
    elif choice == "2":
        u = input("  Edge from: ").strip()
        v = input("  Edge to  : ").strip()
        restore_edge(graph, u, v)
    elif choice == "3":
        restore_all(graph)
    else:
        print("  [ERROR] Invalid option.")


def action_send_packet() -> None:
    """Prompt for src/dst and send a packet with self-healing."""
    src = input("  Source node     : ").strip()
    dst = input("  Destination node: ").strip()
    print("  Algorithm options: dijkstra | bellman_ford | astar")
    algo = input("  Choose algorithm (default=dijkstra): ").strip() or "dijkstra"
    send_packet(graph, src, dst, algorithm=algo)


def action_generate_random() -> None:
    """Generate a random network."""
    global graph
    try:
        n = int(input("  Number of nodes (default=6): ").strip() or "6")
        p = float(input("  Edge probability (0-1, default=0.4): ").strip() or "0.4")
    except ValueError:
        n, p = 6, 0.4
    graph = NetworkGraph.generate_random(num_nodes=n, edge_probability=p)
    print(graph)


def action_visualize() -> None:
    """Open a matplotlib window showing the current network."""
    # Optionally compute a path to highlight
    show_path = input("  Highlight a path? (y/n, default=n): ").strip().lower()
    path = None
    if show_path == "y":
        src = input("    Source node     : ").strip()
        dst = input("    Destination node: ").strip()
        from network.routing import dijkstra as _dijk
        result = _dijk(graph, src, dst)
        if result:
            _, path = result
            print(f"    Path to highlight: {' -> '.join(path)}")
        else:
            print("    [!] No path found -- showing graph without highlight.")
    visualize(graph, path=path)


def action_show_topology() -> None:
    """Print the full topology table."""
    if not graph.get_nodes():
        print("  (empty network)")
    else:
        print(graph)


# -- Main menu ----------------------------------------------------------------

MENU = """
+----------------------------------------------------------+
|       SELF-HEALING NETWORK SYSTEM  --  MAIN MENU         |
+----------------------------------------------------------+
|  1.  Create sample network                               |
|  2.  Add node                                            |
|  3.  Remove node                                         |
|  4.  Add edge (link)                                     |
|  5.  Remove edge (link)                                  |
|  6.  Simulate failure                                    |
|  7.  Restore (heal) failure                              |
|  8.  Send packet (with self-healing)                     |
|  9.  Generate random network                             |
| 10.  Visualise network                                   |
| 11.  Show topology                                       |
|  0.  Exit                                                |
+----------------------------------------------------------+
"""


def main() -> None:
    """Run the interactive menu loop."""
    _banner("Welcome to the Self-Healing Network Simulator!")

    actions = {
        "1": ("Create sample network", action_create_sample_network),
        "2": ("Add node", action_add_node),
        "3": ("Remove node", action_remove_node),
        "4": ("Add edge", action_add_edge),
        "5": ("Remove edge", action_remove_edge),
        "6": ("Simulate failure", action_simulate_failure),
        "7": ("Restore failure", action_restore),
        "8": ("Send packet", action_send_packet),
        "9": ("Generate random network", action_generate_random),
        "10": ("Visualise network", action_visualize),
        "11": ("Show topology", action_show_topology),
        "0": ("Exit", None),
    }

    while True:
        print(MENU)
        choice = input("  Enter choice: ").strip()

        if choice == "0":
            print("\n  Goodbye!\n")
            sys.exit(0)

        entry = actions.get(choice)
        if entry is None:
            print("  [ERROR] Invalid choice, try again.")
            continue

        label, func = entry
        _banner(label)
        try:
            func()
        except Exception as exc:
            logger.exception(f"Error in '{label}': {exc}")
            print(f"  [ERROR] An error occurred: {exc}")


if __name__ == "__main__":
    main()
