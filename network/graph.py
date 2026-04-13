# =============================================================================
# network/graph.py -- Graph-based Network Model
# =============================================================================
"""
Represents the network as a weighted, undirected graph using an adjacency list.

Key concepts
------------
* **Node**  : A router in the network (identified by a string name).
* **Edge**  : A bidirectional link between two routers with a numeric weight
              (representing latency or cost).
* **Failure tracking** : The graph keeps sets of *failed nodes* and
              *failed edges* so that routing algorithms can skip them.

The class also provides a helper to generate a random network for quick demos.
"""

from __future__ import annotations

import random
from typing import Dict, List, Optional, Set, Tuple

from utils.logger import get_logger

logger = get_logger("NetworkGraph")


class NetworkGraph:
    """Weighted undirected graph with failure-state tracking."""

    def __init__(self):
        # Adjacency list: {node: {neighbour: weight, ...}, ...}
        self._adj: Dict[str, Dict[str, float]] = {}

        # Sets that record which nodes/edges are currently down
        self._failed_nodes: Set[str] = set()
        self._failed_edges: Set[Tuple[str, str]] = set()

    # -----------------------------------------------------------------
    # Node operations
    # -----------------------------------------------------------------
    def add_node(self, node: str) -> None:
        """Add a router node to the network (no-op if it already exists)."""
        if node not in self._adj:
            self._adj[node] = {}
            logger.info(f"Node '{node}' added.")
        else:
            logger.warning(f"Node '{node}' already exists.")

    def remove_node(self, node: str) -> None:
        """Remove a node and ALL of its connected edges."""
        if node not in self._adj:
            logger.warning(f"Node '{node}' does not exist.")
            return
        # Remove edges from neighbours pointing to this node
        for neighbour in list(self._adj[node].keys()):
            self._adj[neighbour].pop(node, None)
        del self._adj[node]
        # Clean up failure records
        self._failed_nodes.discard(node)
        self._failed_edges = {
            (u, v) for u, v in self._failed_edges if u != node and v != node
        }
        logger.info(f"Node '{node}' and its edges removed.")

    def get_nodes(self) -> List[str]:
        """Return a sorted list of all node names."""
        return sorted(self._adj.keys())

    # -----------------------------------------------------------------
    # Edge operations
    # -----------------------------------------------------------------
    def add_edge(self, u: str, v: str, weight: float = 1.0) -> None:
        """
        Add a bidirectional link between *u* and *v* with the given weight.
        Both nodes are created automatically if they don't already exist.
        """
        if weight <= 0:
            logger.error("Edge weight must be positive.")
            return
        # Auto-create nodes
        self.add_node(u)
        self.add_node(v)
        self._adj[u][v] = weight
        self._adj[v][u] = weight
        logger.info(f"Edge {u} <-> {v} (weight={weight}) added.")

    def remove_edge(self, u: str, v: str) -> None:
        """Remove the bidirectional link between *u* and *v*."""
        removed = False
        if u in self._adj and v in self._adj[u]:
            del self._adj[u][v]
            removed = True
        if v in self._adj and u in self._adj[v]:
            del self._adj[v][u]
            removed = True
        if removed:
            self._failed_edges.discard((u, v))
            self._failed_edges.discard((v, u))
            logger.info(f"Edge {u} <-> {v} removed.")
        else:
            logger.warning(f"Edge {u} <-> {v} does not exist.")

    def get_edges(self) -> List[Tuple[str, str, float]]:
        """Return a list of unique edges as (u, v, weight) tuples."""
        seen: Set[Tuple[str, str]] = set()
        edges: List[Tuple[str, str, float]] = []
        for u in self._adj:
            for v, w in self._adj[u].items():
                if (v, u) not in seen:
                    edges.append((u, v, w))
                    seen.add((u, v))
        return edges

    # -----------------------------------------------------------------
    # Neighbour / weight queries (respect failure state)
    # -----------------------------------------------------------------
    def get_active_neighbours(self, node: str) -> Dict[str, float]:
        """
        Return {neighbour: weight} for *node*, **excluding** failed
        nodes and failed edges.
        """
        if node not in self._adj or node in self._failed_nodes:
            return {}
        result: Dict[str, float] = {}
        for nbr, w in self._adj[node].items():
            if nbr in self._failed_nodes:
                continue
            if (node, nbr) in self._failed_edges or (nbr, node) in self._failed_edges:
                continue
            result[nbr] = w
        return result

    def get_weight(self, u: str, v: str) -> Optional[float]:
        """Return the weight of edge u-v, or None if it doesn't exist."""
        return self._adj.get(u, {}).get(v, None)

    # -----------------------------------------------------------------
    # Failure state management
    # -----------------------------------------------------------------
    def fail_node(self, node: str) -> None:
        """Mark a node as failed (down)."""
        if node not in self._adj:
            logger.warning(f"Cannot fail unknown node '{node}'.")
            return
        self._failed_nodes.add(node)
        logger.info(f"[!] Node '{node}' has FAILED.")

    def fail_edge(self, u: str, v: str) -> None:
        """Mark an edge as failed (link down)."""
        if u not in self._adj or v not in self._adj.get(u, {}):
            logger.warning(f"Cannot fail unknown edge {u} <-> {v}.")
            return
        self._failed_edges.add((u, v))
        logger.info(f"[!] Edge {u} <-> {v} has FAILED.")

    def restore_node(self, node: str) -> None:
        """Bring a failed node back online."""
        self._failed_nodes.discard(node)
        logger.info(f"[OK] Node '{node}' restored.")

    def restore_edge(self, u: str, v: str) -> None:
        """Bring a failed edge back online."""
        self._failed_edges.discard((u, v))
        self._failed_edges.discard((v, u))
        logger.info(f"[OK] Edge {u} <-> {v} restored.")

    def restore_all(self) -> None:
        """Heal every failure in the network."""
        self._failed_nodes.clear()
        self._failed_edges.clear()
        logger.info("[OK] All failures restored.")

    @property
    def failed_nodes(self) -> Set[str]:
        return set(self._failed_nodes)

    @property
    def failed_edges(self) -> Set[Tuple[str, str]]:
        return set(self._failed_edges)

    # -----------------------------------------------------------------
    # Random network generator
    # -----------------------------------------------------------------
    @staticmethod
    def generate_random(
        num_nodes: int = 6,
        edge_probability: float = 0.4,
        max_weight: int = 10,
    ) -> "NetworkGraph":
        """
        Create a random connected-ish network.

        1. Nodes are named R1, R2, ..., Rn.
        2. A spanning path R1-R2-...-Rn guarantees connectivity.
        3. Extra edges are added with the given probability.
        """
        graph = NetworkGraph()
        nodes = [f"R{i}" for i in range(1, num_nodes + 1)]

        for n in nodes:
            graph.add_node(n)

        # Guarantee a connected backbone
        for i in range(len(nodes) - 1):
            w = random.randint(1, max_weight)
            graph.add_edge(nodes[i], nodes[i + 1], w)

        # Sprinkle additional random edges
        for i in range(len(nodes)):
            for j in range(i + 2, len(nodes)):
                if random.random() < edge_probability:
                    w = random.randint(1, max_weight)
                    graph.add_edge(nodes[i], nodes[j], w)

        logger.info(
            f"Random network generated: {num_nodes} nodes, "
            f"{len(graph.get_edges())} edges."
        )
        return graph

    # -----------------------------------------------------------------
    # Pretty-print
    # -----------------------------------------------------------------
    def __str__(self) -> str:
        lines = ["=== Network Topology ==="]
        for node in sorted(self._adj):
            status = " [FAILED]" if node in self._failed_nodes else ""
            neighbours = ", ".join(
                f"{nbr}(w={w})" for nbr, w in sorted(self._adj[node].items())
            )
            lines.append(f"  {node}{status} -> {neighbours}")
        if self._failed_edges:
            lines.append("  Failed edges: " + ", ".join(
                f"{u}<->{v}" for u, v in self._failed_edges
            ))
        return "\n".join(lines)
