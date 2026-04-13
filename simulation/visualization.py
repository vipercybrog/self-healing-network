# =============================================================================
# simulation/visualization.py — Network graph visualisation
# =============================================================================
"""
Uses **networkx** (for layout) and **matplotlib** (for drawing) to display:

* All nodes and edges of the network.
* **Failed nodes** — shown in red.
* **Failed edges** — shown as red dashed lines.
* **Active path** — highlighted in bright green.

Call `visualize()` with an optional *path* list to see the current state.
"""

from __future__ import annotations

from typing import List, Optional, Set, Tuple

import matplotlib.pyplot as plt
import networkx as nx

from network.graph import NetworkGraph
from utils.logger import get_logger

logger = get_logger("Visualization")


def visualize(
    graph: NetworkGraph,
    path: Optional[List[str]] = None,
    title: str = "Self-Healing Network",
) -> None:
    """
    Draw the network and optionally highlight a *path*.

    Colour scheme
    -------------
    * Normal nodes  : dodgerblue
    * Failed nodes  : red
    * Normal edges  : grey
    * Failed edges  : red dashed
    * Path edges    : limegreen (thick)
    * Path nodes    : limegreen
    """
    # Build a networkx graph for layout computation
    G = nx.Graph()
    for node in graph.get_nodes():
        G.add_node(node)
    for u, v, w in graph.get_edges():
        G.add_edge(u, v, weight=w)

    pos = nx.spring_layout(G, seed=42, k=1.5)  # Deterministic layout

    failed_nodes: Set[str] = graph.failed_nodes
    failed_edges: Set[Tuple[str, str]] = graph.failed_edges

    # Classify nodes
    normal_nodes = [n for n in G.nodes if n not in failed_nodes]
    red_nodes = [n for n in G.nodes if n in failed_nodes]

    # Classify edges
    path_edge_set: Set[Tuple[str, str]] = set()
    if path and len(path) >= 2:
        for i in range(len(path) - 1):
            path_edge_set.add((path[i], path[i + 1]))
            path_edge_set.add((path[i + 1], path[i]))

    normal_edges = []
    failed_edge_list = []
    path_edges = []
    for u, v, _w in graph.get_edges():
        if (u, v) in path_edge_set or (v, u) in path_edge_set:
            path_edges.append((u, v))
        elif (u, v) in failed_edges or (v, u) in failed_edges:
            failed_edge_list.append((u, v))
        else:
            normal_edges.append((u, v))

    # Path nodes (for highlighting)
    path_node_set = set(path) if path else set()
    highlight_nodes = [n for n in normal_nodes if n in path_node_set]
    plain_nodes = [n for n in normal_nodes if n not in path_node_set]

    # ----- Draw -----
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.set_title(title, fontsize=16, fontweight="bold")

    # Normal nodes
    nx.draw_networkx_nodes(
        G, pos, nodelist=plain_nodes, node_color="dodgerblue",
        node_size=700, ax=ax, edgecolors="white", linewidths=2
    )
    # Path-highlighted nodes
    if highlight_nodes:
        nx.draw_networkx_nodes(
            G, pos, nodelist=highlight_nodes, node_color="limegreen",
            node_size=800, ax=ax, edgecolors="darkgreen", linewidths=2.5
        )
    # Failed nodes
    if red_nodes:
        nx.draw_networkx_nodes(
            G, pos, nodelist=red_nodes, node_color="red",
            node_size=700, ax=ax, edgecolors="darkred", linewidths=2,
            alpha=0.7
        )

    # Normal edges
    nx.draw_networkx_edges(
        G, pos, edgelist=normal_edges, edge_color="grey",
        width=2, ax=ax, alpha=0.6
    )
    # Failed edges
    if failed_edge_list:
        nx.draw_networkx_edges(
            G, pos, edgelist=failed_edge_list, edge_color="red",
            width=2.5, style="dashed", ax=ax, alpha=0.8
        )
    # Path edges
    if path_edges:
        nx.draw_networkx_edges(
            G, pos, edgelist=path_edges, edge_color="limegreen",
            width=4, ax=ax
        )

    # Labels
    nx.draw_networkx_labels(G, pos, font_size=11, font_weight="bold", ax=ax)

    # Edge weight labels
    edge_labels = {(u, v): f"{w}" for u, v, w in graph.get_edges()}
    nx.draw_networkx_edge_labels(
        G, pos, edge_labels=edge_labels, font_size=9, ax=ax
    )

    # Legend
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], marker='o', color='w', markerfacecolor='dodgerblue',
               markersize=12, label='Active Node'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor='red',
               markersize=12, label='Failed Node'),
        Line2D([0], [0], color='grey', linewidth=2, label='Active Link'),
        Line2D([0], [0], color='red', linewidth=2, linestyle='--',
               label='Failed Link'),
        Line2D([0], [0], marker='o', color='limegreen', markerfacecolor='limegreen',
               markersize=12, linewidth=3, label='Path'),
    ]
    ax.legend(handles=legend_elements, loc="upper left", fontsize=9)

    ax.axis("off")
    plt.tight_layout()
    plt.show()
    logger.info("Network visualisation displayed.")
