# =============================================================================
# network/routing.py — Shortest-path routing algorithms
# =============================================================================
"""
Provides three routing algorithms that operate on a `NetworkGraph`:

1. **Dijkstra's Algorithm** (mandatory) — classic greedy shortest-path.
2. **Bellman-Ford**  (bonus)           — handles negative weights (not common
   in networking, but included for completeness).
3. **A-star Search**   (bonus)          -- heuristic-guided search; uses a
   user-supplied heuristic or defaults to zero (degenerates to Dijkstra).

All algorithms automatically **skip failed nodes and failed edges** by
querying `graph.get_active_neighbours()`.
"""

from __future__ import annotations

import heapq
import math
from typing import Callable, Dict, List, Optional, Tuple

from network.graph import NetworkGraph
from utils.logger import get_logger

logger = get_logger("Routing")

# Type alias for a path result: (total_cost, [node list])
PathResult = Optional[Tuple[float, List[str]]]


# -------------------------------------------------------------------------
# 1. Dijkstra's Algorithm
# -------------------------------------------------------------------------
def dijkstra(graph: NetworkGraph, src: str, dst: str) -> PathResult:
    """
    Find the shortest path from *src* to *dst* using Dijkstra's algorithm.

    Returns
    -------
    (cost, [path])  on success, or **None** if no path exists.

    How it works (simplified)
    -------------------------
    1. Maintain a priority queue (min-heap) keyed by tentative distance.
    2. Pop the node with the smallest distance.
    3. For each active neighbour, relax the edge if a shorter path is found.
    4. Repeat until the destination is popped or the queue is empty.
    """
    if src not in graph.get_nodes() or dst not in graph.get_nodes():
        logger.error(f"Source '{src}' or destination '{dst}' not in graph.")
        return None

    # dist[node] = shortest known distance from src
    dist: Dict[str, float] = {n: math.inf for n in graph.get_nodes()}
    dist[src] = 0.0

    # prev[node] = predecessor on the shortest path
    prev: Dict[str, Optional[str]] = {n: None for n in graph.get_nodes()}

    # Min-heap entries: (distance, node)
    heap: List[Tuple[float, str]] = [(0.0, src)]
    visited = set()

    while heap:
        d, u = heapq.heappop(heap)

        if u in visited:
            continue
        visited.add(u)

        if u == dst:
            break  # Found shortest path to destination

        for nbr, weight in graph.get_active_neighbours(u).items():
            if nbr in visited:
                continue
            new_dist = d + weight
            if new_dist < dist[nbr]:
                dist[nbr] = new_dist
                prev[nbr] = u
                heapq.heappush(heap, (new_dist, nbr))

    # Reconstruct path
    if dist[dst] == math.inf:
        logger.warning(f"No path from {src} to {dst} (Dijkstra).")
        return None

    path = _reconstruct(prev, src, dst)
    logger.info(f"Dijkstra {src}->{dst}: cost={dist[dst]}, path={path}")
    return (dist[dst], path)


# -------------------------------------------------------------------------
# 2. Bellman-Ford Algorithm
# -------------------------------------------------------------------------
def bellman_ford(graph: NetworkGraph, src: str, dst: str) -> PathResult:
    """
    Find the shortest path using the Bellman-Ford algorithm.

    Unlike Dijkstra, Bellman-Ford can handle **negative edge weights**
    (though they are unusual in networking).  It runs in O(V·E) time.

    Steps
    -----
    1. Initialise all distances to ∞, source to 0.
    2. Relax every active edge V-1 times.
    3. If any distance still decreases, a negative cycle exists (error).
    """
    nodes = graph.get_nodes()
    if src not in nodes or dst not in nodes:
        logger.error(f"Source '{src}' or destination '{dst}' not in graph.")
        return None

    dist: Dict[str, float] = {n: math.inf for n in nodes}
    dist[src] = 0.0
    prev: Dict[str, Optional[str]] = {n: None for n in nodes}

    # Collect active edges (both directions for undirected)
    active_edges: List[Tuple[str, str, float]] = []
    for u in nodes:
        for v, w in graph.get_active_neighbours(u).items():
            active_edges.append((u, v, w))

    # Relax V - 1 times
    for _ in range(len(nodes) - 1):
        updated = False
        for u, v, w in active_edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                prev[v] = u
                updated = True
        if not updated:
            break  # Early exit — no further improvements possible

    # Negative cycle detection
    for u, v, w in active_edges:
        if dist[u] + w < dist[v]:
            logger.error("Negative-weight cycle detected (Bellman-Ford).")
            return None

    if dist[dst] == math.inf:
        logger.warning(f"No path from {src} to {dst} (Bellman-Ford).")
        return None

    path = _reconstruct(prev, src, dst)
    logger.info(f"Bellman-Ford {src}->{dst}: cost={dist[dst]}, path={path}")
    return (dist[dst], path)


# -------------------------------------------------------------------------
# 3. A* Search
# -------------------------------------------------------------------------
def astar(
    graph: NetworkGraph,
    src: str,
    dst: str,
    heuristic: Optional[Callable[[str, str], float]] = None,
) -> PathResult:
    """
    A* search from *src* to *dst*.

    Parameters
    ----------
    heuristic : callable(node, destination) -> float
        An admissible heuristic estimating the remaining cost.
        If ``None``, defaults to 0 (making A* behave like Dijkstra).

    How it works
    ------------
    Same as Dijkstra but the priority is ``g(n) + h(n)`` where
    *g* is the actual cost so far and *h* is the heuristic estimate.
    """
    if src not in graph.get_nodes() or dst not in graph.get_nodes():
        logger.error(f"Source '{src}' or destination '{dst}' not in graph.")
        return None

    if heuristic is None:
        heuristic = lambda _n, _d: 0.0  # Zero heuristic → Dijkstra

    g_score: Dict[str, float] = {n: math.inf for n in graph.get_nodes()}
    g_score[src] = 0.0
    prev: Dict[str, Optional[str]] = {n: None for n in graph.get_nodes()}

    # Heap entries: (f_score, node)
    open_set: List[Tuple[float, str]] = [(heuristic(src, dst), src)]
    closed = set()

    while open_set:
        _f, u = heapq.heappop(open_set)

        if u in closed:
            continue
        closed.add(u)

        if u == dst:
            break

        for nbr, weight in graph.get_active_neighbours(u).items():
            if nbr in closed:
                continue
            tentative_g = g_score[u] + weight
            if tentative_g < g_score[nbr]:
                g_score[nbr] = tentative_g
                prev[nbr] = u
                f = tentative_g + heuristic(nbr, dst)
                heapq.heappush(open_set, (f, nbr))

    if g_score[dst] == math.inf:
        logger.warning(f"No path from {src} to {dst} (A*).")
        return None

    path = _reconstruct(prev, src, dst)
    logger.info(f"A* {src}->{dst}: cost={g_score[dst]}, path={path}")
    return (g_score[dst], path)


# -------------------------------------------------------------------------
# Helper — path reconstruction
# -------------------------------------------------------------------------
def _reconstruct(
    prev: Dict[str, Optional[str]], src: str, dst: str
) -> List[str]:
    """Walk backwards through the *prev* map to build the path list."""
    path = []
    current: Optional[str] = dst
    while current is not None:
        path.append(current)
        current = prev[current]
    path.reverse()
    return path
