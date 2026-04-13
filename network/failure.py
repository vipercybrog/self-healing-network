# =============================================================================
# network/failure.py — Failure simulation engine
# =============================================================================
"""
Provides helpers to inject failures into a `NetworkGraph`, either
**manually** (user picks the target) or **randomly** (coin-flip per node/edge).

Also exposes restoration (healing) helpers.
"""

from __future__ import annotations

import random
from typing import List, Tuple

from network.graph import NetworkGraph
from utils.logger import get_logger

logger = get_logger("Failure")


# -------------------------------------------------------------------------
# Manual failure triggers
# -------------------------------------------------------------------------
def trigger_node_failure(graph: NetworkGraph, node: str) -> bool:
    """
    Mark *node* as failed.  Returns True on success.

    Example
    -------
    >>> trigger_node_failure(graph, "R3")
    True
    """
    if node not in graph.get_nodes():
        logger.error(f"Node '{node}' not found in the network.")
        return False
    graph.fail_node(node)
    return True


def trigger_edge_failure(graph: NetworkGraph, u: str, v: str) -> bool:
    """
    Mark the edge *u*↔*v* as failed.  Returns True on success.
    """
    if graph.get_weight(u, v) is None:
        logger.error(f"Edge {u} <-> {v} not found in the network.")
        return False
    graph.fail_edge(u, v)
    return True


# -------------------------------------------------------------------------
# Random failure triggers
# -------------------------------------------------------------------------
def random_node_failure(
    graph: NetworkGraph, probability: float = 0.2
) -> List[str]:
    """
    Fail each **active** node independently with the given *probability*.

    Returns a list of nodes that were just failed.
    """
    failed: List[str] = []
    for node in graph.get_nodes():
        if node in graph.failed_nodes:
            continue  # Already down
        if random.random() < probability:
            graph.fail_node(node)
            failed.append(node)
    if failed:
        logger.info(f"Random node failures triggered: {failed}")
    else:
        logger.info("Random node failure pass — no nodes affected.")
    return failed


def random_edge_failure(
    graph: NetworkGraph, probability: float = 0.2
) -> List[Tuple[str, str]]:
    """
    Fail each **active** edge independently with the given *probability*.

    Returns a list of (u, v) edges that were just failed.
    """
    failed: List[Tuple[str, str]] = []
    for u, v, _w in graph.get_edges():
        if (u, v) in graph.failed_edges or (v, u) in graph.failed_edges:
            continue
        if random.random() < probability:
            graph.fail_edge(u, v)
            failed.append((u, v))
    if failed:
        logger.info(f"Random edge failures triggered: {failed}")
    else:
        logger.info("Random edge failure pass — no edges affected.")
    return failed


# -------------------------------------------------------------------------
# Restoration helpers
# -------------------------------------------------------------------------
def restore_node(graph: NetworkGraph, node: str) -> None:
    """Bring *node* back online."""
    graph.restore_node(node)


def restore_edge(graph: NetworkGraph, u: str, v: str) -> None:
    """Bring edge *u*↔*v* back online."""
    graph.restore_edge(u, v)


def restore_all(graph: NetworkGraph) -> None:
    """Heal every failure in the network at once."""
    graph.restore_all()
