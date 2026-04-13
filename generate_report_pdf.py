"""
generate_report_pdf.py — Generates a professional PDF report for submission.
Run:  python generate_report_pdf.py
Output: Self_Healing_Network_Report.pdf (in project root)
"""
import os, sys, textwrap
sys.path.insert(0, os.path.dirname(__file__))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D
import networkx as nx
from fpdf import FPDF

OUT_DIR = os.path.join(os.path.dirname(__file__), "_report_images")
os.makedirs(OUT_DIR, exist_ok=True)

# ============================================================================
# 1.  GENERATE DIAGRAM IMAGES
# ============================================================================

def fig_architecture():
    """System architecture block diagram."""
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis("off")
    ax.set_title("System Architecture — Layered Design", fontsize=16, fontweight="bold", pad=15)

    layers = [
        (0.5, 5.5, 9, 1.1, "#2196F3", "UI Layer", ["main.py — CLI Menu System"]),
        (0.5, 3.8, 9, 1.1, "#4CAF50", "Simulation Layer", ["traffic.py — Packet Simulation", "visualization.py — Graph Rendering"]),
        (0.5, 2.1, 9, 1.1, "#FF9800", "Network Core Layer", ["graph.py — Network Model", "routing.py — Algorithms", "failure.py — Failure Engine"]),
        (0.5, 0.4, 9, 1.1, "#9C27B0", "Utility Layer", ["logger.py — Centralized Logging"]),
    ]
    for x, y, w, h, color, title, items in layers:
        rect = mpatches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1",
                                        facecolor=color, alpha=0.25, edgecolor=color, linewidth=2)
        ax.add_patch(rect)
        ax.text(x + 0.15, y + h - 0.25, title, fontsize=12, fontweight="bold", color=color)
        for i, item in enumerate(items):
            ax.text(x + 0.4, y + h - 0.55 - i * 0.28, f"• {item}", fontsize=9, color="#333")

    # Arrows
    for yy in [5.5, 3.8, 2.1]:
        ax.annotate("", xy=(5, yy), xytext=(5, yy + 0.15),
                     arrowprops=dict(arrowstyle="->", color="grey", lw=1.5))

    plt.tight_layout()
    path = os.path.join(OUT_DIR, "architecture.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_sample_topology():
    """7-router sample network graph."""
    G = nx.Graph()
    edges = [("R1","R2",2),("R2","R3",3),("R1","R4",4),("R2","R5",1),
             ("R3","R6",2),("R4","R5",5),("R5","R6",1),("R5","R7",3)]
    for u, v, w in edges:
        G.add_edge(u, v, weight=w)

    pos = nx.spring_layout(G, seed=42, k=1.5)
    fig, ax = plt.subplots(figsize=(8, 6))
    nx.draw_networkx_nodes(G, pos, node_color="dodgerblue", node_size=800, ax=ax, edgecolors="white", linewidths=2)
    nx.draw_networkx_edges(G, pos, edge_color="grey", width=2, ax=ax)
    nx.draw_networkx_labels(G, pos, font_size=12, font_weight="bold", ax=ax)
    edge_labels = {(u, v): str(d["weight"]) for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=10, ax=ax)
    ax.set_title("Sample Network Topology (7 Routers, 8 Links)", fontsize=14, fontweight="bold")
    ax.axis("off")
    plt.tight_layout()
    path = os.path.join(OUT_DIR, "topology.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_before_after_failure():
    """Before and after failure — side by side."""
    G = nx.Graph()
    edges = [("R1","R2",2),("R2","R3",3),("R1","R4",4),("R2","R5",1),
             ("R3","R6",2),("R4","R5",5),("R5","R6",1),("R5","R7",3)]
    for u, v, w in edges:
        G.add_edge(u, v, weight=w)
    pos = nx.spring_layout(G, seed=42, k=1.5)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))

    # Before failure
    ax1.set_title("Before Failure\nPath: R1->R2->R5->R6 (cost=4)", fontsize=12, fontweight="bold", color="green")
    path_before = [("R1","R2"),("R2","R5"),("R5","R6")]
    path_nodes = {"R1","R2","R5","R6"}
    colors1 = ["limegreen" if n in path_nodes else "dodgerblue" for n in G.nodes]
    nx.draw_networkx_nodes(G, pos, node_color=colors1, node_size=700, ax=ax1, edgecolors="white", linewidths=2)
    nx.draw_networkx_edges(G, pos, edge_color="grey", width=1.5, ax=ax1, alpha=0.5)
    nx.draw_networkx_edges(G, pos, edgelist=path_before, edge_color="limegreen", width=4, ax=ax1)
    nx.draw_networkx_labels(G, pos, font_size=11, font_weight="bold", ax=ax1)
    edge_labels = {(u, v): str(d["weight"]) for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=9, ax=ax1)
    ax1.axis("off")

    # After failure
    ax2.set_title("After R5 Failure (Self-Healed)\nPath: R1->R2->R3->R6 (cost=7)", fontsize=12, fontweight="bold", color="orange")
    path_after = [("R1","R2"),("R2","R3"),("R3","R6")]
    path_nodes2 = {"R1","R2","R3","R6"}
    colors2 = []
    for n in G.nodes:
        if n == "R5": colors2.append("red")
        elif n in path_nodes2: colors2.append("limegreen")
        else: colors2.append("dodgerblue")
    nx.draw_networkx_nodes(G, pos, node_color=colors2, node_size=700, ax=ax2, edgecolors="white", linewidths=2)
    nx.draw_networkx_edges(G, pos, edge_color="grey", width=1.5, ax=ax2, alpha=0.5)
    nx.draw_networkx_edges(G, pos, edgelist=path_after, edge_color="limegreen", width=4, ax=ax2)
    nx.draw_networkx_labels(G, pos, font_size=11, font_weight="bold", ax=ax2)
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=9, ax=ax2)
    ax2.axis("off")

    fig.suptitle("Self-Healing Demonstration — Automatic Rerouting", fontsize=15, fontweight="bold", y=1.02)
    plt.tight_layout()
    path = os.path.join(OUT_DIR, "before_after.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_algo_comparison():
    """Bar chart comparing algorithm complexities."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    algos = ["Dijkstra", "Bellman-Ford", "A*"]
    # Normalized "complexity score" for visual comparison
    time_scores = [3, 7, 3]
    space_scores = [2, 2, 2]
    x = range(len(algos))
    w = 0.3
    ax.bar([i - w/2 for i in x], time_scores, w, label="Time Complexity (relative)", color="#2196F3", alpha=0.8)
    ax.bar([i + w/2 for i in x], space_scores, w, label="Space Complexity (relative)", color="#FF9800", alpha=0.8)
    ax.set_xticks(list(x))
    ax.set_xticklabels(algos, fontsize=12)
    ax.set_ylabel("Relative Complexity", fontsize=11)
    ax.set_title("Algorithm Complexity Comparison", fontsize=14, fontweight="bold")
    ax.legend(fontsize=10)
    ax.set_ylim(0, 9)
    # Annotate
    labels_time = ["O((V+E)logV)", "O(V·E)", "O((V+E)logV)*"]
    for i, lbl in enumerate(labels_time):
        ax.text(i - w/2, time_scores[i] + 0.2, lbl, ha="center", fontsize=8, color="#1565C0")
    plt.tight_layout()
    path = os.path.join(OUT_DIR, "algo_compare.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_selfheal_flowchart():
    """Self-healing packet delivery flowchart."""
    fig, ax = plt.subplots(figsize=(8, 10))
    ax.set_xlim(0, 8); ax.set_ylim(0, 12); ax.axis("off")
    ax.set_title("Self-Healing Packet Delivery — Flowchart", fontsize=15, fontweight="bold", pad=15)

    def draw_box(x, y, w, h, text, color="#2196F3", shape="rect"):
        if shape == "diamond":
            diamond = plt.Polygon([(x, y+h/2),(x+w/2, y+h),(x+w, y+h/2),(x+w/2, y)],
                                   closed=True, facecolor=color, alpha=0.25, edgecolor=color, linewidth=2)
            ax.add_patch(diamond)
            ax.text(x+w/2, y+h/2, text, ha="center", va="center", fontsize=8, fontweight="bold", wrap=True)
        else:
            rect = mpatches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08",
                                            facecolor=color, alpha=0.2, edgecolor=color, linewidth=2)
            ax.add_patch(rect)
            ax.text(x+w/2, y+h/2, text, ha="center", va="center", fontsize=9, fontweight="bold")

    def arrow(x1, y1, x2, y2, label=""):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", color="#555", lw=1.5))
        if label:
            mx, my = (x1+x2)/2, (y1+y2)/2
            ax.text(mx+0.1, my, label, fontsize=8, color="#888")

    # Nodes
    draw_box(2.5, 11, 3, 0.6, "Start: send_packet(src, dst)", "#4CAF50")
    draw_box(2.5, 9.8, 3, 0.6, "Compute Shortest Path", "#2196F3")
    draw_box(2.5, 8.4, 3, 0.8, "Path Found?", "#FF9800", "diamond")
    draw_box(2.5, 7.2, 3, 0.6, "Walk Hop-by-Hop", "#2196F3")
    draw_box(2.5, 5.8, 3, 0.8, "Next Hop Alive?", "#FF9800", "diamond")
    draw_box(2.5, 4.4, 3, 0.6, "Move to Next Hop", "#4CAF50")
    draw_box(2.5, 3.0, 3, 0.8, "Reached Destination?", "#FF9800", "diamond")
    draw_box(2.5, 1.6, 3, 0.6, "DELIVERED", "#4CAF50")
    draw_box(6.2, 5.8, 1.5, 0.6, "SELF-HEAL\nRecompute!", "#F44336")
    draw_box(6.2, 8.6, 1.5, 0.5, "FAIL", "#F44336")

    arrow(4, 11, 4, 10.45)
    arrow(4, 9.8, 4, 9.25)
    arrow(4, 8.4, 4, 7.85, "Yes")
    arrow(5.5, 8.8, 6.2, 8.85, "No")
    arrow(4, 7.2, 4, 6.65)
    arrow(4, 5.8, 4, 5.05, "Yes")
    arrow(5.5, 6.2, 6.2, 6.15, "No")
    arrow(6.95, 5.8, 6.95, 5.1)
    arrow(6.2, 5.1, 4, 9.85)
    arrow(4, 4.4, 4, 3.85)
    arrow(4, 3.0, 4, 2.25, "Yes")

    plt.tight_layout()
    path = os.path.join(OUT_DIR, "flowchart.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_project_structure():
    """Project directory structure as a visual."""
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.axis("off")
    ax.set_title("Project Directory Structure", fontsize=14, fontweight="bold", pad=10)
    structure = [
        ("self-healing-network/", 0, True),
        ("main.py (CLI entry — 275 lines)", 1, False),
        ("requirements.txt", 1, False),
        ("test_smoke.py (70 lines)", 1, False),
        ("network/", 1, True),
        ("graph.py (238 lines)", 2, False),
        ("routing.py (232 lines)", 2, False),
        ("failure.py (115 lines)", 2, False),
        ("simulation/", 1, True),
        ("traffic.py (129 lines)", 2, False),
        ("visualization.py (153 lines)", 2, False),
        ("utils/", 1, True),
        ("logger.py (57 lines)", 2, False),
    ]
    y = 0.95
    for name, indent, is_dir in structure:
        prefix = "[DIR] " if is_dir else "[FILE] "
        color = "#1565C0" if is_dir else "#333"
        weight = "bold" if is_dir else "normal"
        ax.text(0.05 + indent * 0.08, y, prefix + name, fontsize=10, color=color,
                fontweight=weight, transform=ax.transAxes, family="monospace")
        y -= 0.07
    plt.tight_layout()
    path = os.path.join(OUT_DIR, "structure.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_data_flow():
    """Data flow between modules."""
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 4); ax.axis("off")
    ax.set_title("Data Flow Between Modules", fontsize=14, fontweight="bold", pad=10)

    boxes = [
        (0.3, 1.5, 1.8, 1, "User\n(CLI Input)", "#9C27B0"),
        (2.5, 1.5, 1.5, 1, "main.py\nMenu", "#2196F3"),
        (4.5, 2.2, 1.8, 0.8, "routing.py\nAlgorithms", "#FF9800"),
        (4.5, 0.8, 1.8, 0.8, "failure.py\nFailures", "#F44336"),
        (6.8, 1.5, 1.8, 1, "graph.py\nNetwork\nModel", "#4CAF50"),
        (6.8, 0, 1.8, 0.8, "traffic.py\nPackets", "#00BCD4"),
    ]
    for x, y, w, h, text, color in boxes:
        rect = mpatches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08",
                                        facecolor=color, alpha=0.2, edgecolor=color, linewidth=2)
        ax.add_patch(rect)
        ax.text(x+w/2, y+h/2, text, ha="center", va="center", fontsize=8, fontweight="bold")

    arrows = [(2.1, 2, 2.5, 2), (4, 2, 4.5, 2.6), (4, 1.8, 4.5, 1.2),
              (6.3, 2.6, 6.8, 2.1), (6.3, 1.2, 6.8, 1.7), (4, 1.5, 6.8, 0.4)]
    for x1, y1, x2, y2 in arrows:
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                     arrowprops=dict(arrowstyle="->", color="#555", lw=1.5))

    plt.tight_layout()
    path = os.path.join(OUT_DIR, "dataflow.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


# ============================================================================
# 2.  BUILD PDF
# ============================================================================

class ReportPDF(FPDF):
    BLUE = (33, 150, 243)
    DARK = (33, 33, 33)
    GREY = (100, 100, 100)
    WHITE = (255, 255, 255)
    LIGHT_BG = (245, 247, 250)

    def header(self):
        if self.page_no() > 1:
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(*self.GREY)
            self.cell(0, 8, "Self-Healing Network System - Project Report", align="C")
            self.ln(4)
            self.set_draw_color(*self.BLUE)
            self.line(10, self.get_y(), 200, self.get_y())
            self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(*self.GREY)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def section_title(self, num, title):
        self.ln(6)
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(*self.BLUE)
        self.cell(0, 10, f"{num}. {title}", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*self.BLUE)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(3)
        self.set_text_color(*self.DARK)

    def sub_title(self, title):
        self.ln(3)
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(50, 50, 50)
        self.cell(0, 7, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)
        self.set_text_color(*self.DARK)

    def body_text(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*self.DARK)
        self.multi_cell(0, 5.5, text)
        self.ln(1)

    def bullet(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*self.DARK)
        self.cell(0, 5.5, "  -  " + text, new_x="LMARGIN", new_y="NEXT")

    def add_table(self, headers, rows, col_widths=None):
        if col_widths is None:
            col_widths = [190 // len(headers)] * len(headers)
        # Header
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(*self.BLUE)
        self.set_text_color(*self.WHITE)
        for i, h in enumerate(headers):
            self.cell(col_widths[i], 7, h, border=1, fill=True, align="C")
        self.ln()
        # Rows
        self.set_font("Helvetica", "", 9)
        self.set_text_color(*self.DARK)
        fill = False
        for row in rows:
            if self.get_y() > 265:
                self.add_page()
            if fill:
                self.set_fill_color(*self.LIGHT_BG)
            else:
                self.set_fill_color(*self.WHITE)
            max_h = 7
            for i, cell_text in enumerate(row):
                self.cell(col_widths[i], max_h, str(cell_text), border=1, fill=True, align="C")
            self.ln()
            fill = not fill
        self.ln(2)

    def add_image_centered(self, path, w=160):
        if self.get_y() + 80 > 270:
            self.add_page()
        x = (210 - w) / 2
        self.image(path, x=x, w=w)
        self.ln(5)

    def code_block(self, text):
        self.set_font("Courier", "", 9)
        self.set_fill_color(240, 240, 240)
        self.set_text_color(30, 30, 30)
        for line in text.strip().split("\n"):
            if self.get_y() > 270:
                self.add_page()
            self.cell(5)
            self.cell(180, 5, line, fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(3)
        self.set_text_color(*self.DARK)


def build_pdf(images):
    pdf = ReportPDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)

    # ---- COVER PAGE ----
    pdf.add_page()
    pdf.ln(40)
    pdf.set_font("Helvetica", "B", 28)
    pdf.set_text_color(*ReportPDF.BLUE)
    pdf.cell(0, 15, "Self-Healing Network System", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    pdf.set_font("Helvetica", "", 16)
    pdf.set_text_color(*ReportPDF.GREY)
    pdf.cell(0, 10, "Comprehensive Project Report and Research Paper", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)
    pdf.set_draw_color(*ReportPDF.BLUE)
    pdf.line(60, pdf.get_y(), 150, pdf.get_y())
    pdf.ln(15)
    pdf.set_font("Helvetica", "", 13)
    pdf.set_text_color(*ReportPDF.DARK)
    for line in ["Author: Nishant Raushan", "Date: April 2026",
                 "Language: Python 3.9+", "Domain: Computer Networking, Graph Theory, Simulation"]:
        pdf.cell(0, 8, line, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(30)
    pdf.set_font("Helvetica", "I", 10)
    pdf.set_text_color(*ReportPDF.GREY)
    pdf.cell(0, 8, "A Python-based simulation of a network that automatically detects failures", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "and dynamically reroutes traffic using shortest-path algorithms.", align="C", new_x="LMARGIN", new_y="NEXT")

    # ---- TABLE OF CONTENTS ----
    pdf.add_page()
    pdf.section_title("", "Table of Contents")
    toc = [
        "1. Abstract", "2. Introduction", "3. Problem Statement", "4. Objectives",
        "5. Literature Review & Theoretical Background", "6. System Architecture",
        "7. Project Structure", "8. Detailed Module Analysis",
        "9. Algorithms Used", "10. Data Structures Used",
        "11. Networking Concepts Applied", "12. Libraries & Dependencies",
        "13. Workflow & Execution Flow", "14. Self-Healing Mechanism",
        "15. Visualization System", "16. Testing & Validation",
        "17. Sample Output", "18. Complexity Analysis",
        "19. Strengths & Limitations", "20. Future Scope",
        "21. Conclusion", "22. References"
    ]
    pdf.set_font("Helvetica", "", 11)
    for item in toc:
        pdf.cell(10)
        pdf.cell(0, 7, item, new_x="LMARGIN", new_y="NEXT")

    # ---- 1. ABSTRACT ----
    pdf.add_page()
    pdf.section_title("1", "Abstract")
    pdf.body_text(
        "This report presents a comprehensive analysis of the Self-Healing Network System - a Python-based "
        "simulation of a computer network that automatically detects failures in network nodes (routers) and "
        "links, and dynamically reroutes traffic using shortest-path algorithms without any manual intervention. "
        "The system models the network topology as a weighted undirected graph, employs three routing algorithms "
        "(Dijkstra, Bellman-Ford, and A*), provides a robust failure simulation engine, and offers real-time "
        "visualization using matplotlib and networkx. The project demonstrates core networking concepts including "
        "routing protocols, fault tolerance, and network resilience in an educational, interactive, and extensible framework."
    )

    # ---- 2. INTRODUCTION ----
    pdf.section_title("2", "Introduction")
    pdf.sub_title("2.1 Background")
    pdf.body_text(
        "Modern computer networks must be resilient - they must continue operating even when individual components "
        "fail. In real-world networks (the Internet, enterprise WANs, data centre fabrics), routers and links fail "
        "regularly due to hardware malfunctions, software bugs, congestion, or physical damage. Self-healing networks "
        "are systems that can detect these failures automatically and reroute traffic to maintain connectivity."
    )
    pdf.sub_title("2.2 Motivation")
    pdf.body_text(
        "This project simulates self-healing behaviour in a controlled environment, allowing users to understand how "
        "networks are modelled mathematically (as graphs), experiment with different routing algorithms, observe how "
        "networks respond to failures, and visualize the topology and active paths in real time."
    )
    pdf.sub_title("2.3 Scope")
    pdf.body_text(
        "The system is a simulation, not a real network implementation. It models network topology as a weighted "
        "undirected graph, packet forwarding as hop-by-hop traversal, failure detection via internal state checks, "
        "and self-healing via recomputation of shortest paths from the current position."
    )

    # ---- 3. PROBLEM STATEMENT ----
    pdf.section_title("3", "Problem Statement")
    pdf.body_text(
        "Design and implement a simulation of a self-healing computer network that can automatically detect node "
        "and link failures, dynamically reroute packet traffic using multiple shortest-path algorithms, and provide "
        "visualization of the network state - all without requiring manual intervention during failure recovery."
    )

    # ---- 4. OBJECTIVES ----
    pdf.section_title("4", "Objectives")
    pdf.add_table(
        ["#", "Objective", "Status"],
        [
            ["1", "Model network as weighted undirected graph", "Achieved"],
            ["2", "Implement Dijkstra's algorithm", "Achieved"],
            ["3", "Implement Bellman-Ford algorithm", "Achieved"],
            ["4", "Implement A* search algorithm", "Achieved"],
            ["5", "Simulate manual and random failures", "Achieved"],
            ["6", "Self-healing: auto rerouting on failure", "Achieved"],
            ["7", "Hop-by-hop packet delivery with latency", "Achieved"],
            ["8", "Visualize topology with colour-coded states", "Achieved"],
            ["9", "Menu-driven CLI interface", "Achieved"],
            ["10", "Random network generation", "Achieved"],
            ["11", "Centralized logging of all events", "Achieved"],
        ],
        col_widths=[10, 120, 60]
    )

    # ---- 5. LITERATURE REVIEW ----
    pdf.section_title("5", "Literature Review & Theoretical Background")
    pdf.sub_title("5.1 Graph Theory in Networking")
    pdf.body_text(
        "A computer network can be modelled as a graph G = (V, E) where V is the set of vertices (routers) "
        "and E is the set of edges (links). Each edge has a weight representing cost (latency, bandwidth, etc.). "
        "This project uses a weighted, undirected graph - meaning links are bidirectional with symmetric costs."
    )
    pdf.sub_title("5.2 Shortest-Path Routing")
    pdf.body_text(
        "Dijkstra's Algorithm is used in OSPF (Open Shortest Path First), a link-state routing protocol. "
        "Bellman-Ford Algorithm is used in RIP (Routing Information Protocol), a distance-vector protocol. "
        "A* Search uses heuristic-guided search, relevant in SDN and overlay network path computation."
    )
    pdf.sub_title("5.3 Self-Healing Networks")
    pdf.body_text(
        "Self-healing is the ability to detect, diagnose, and recover from failures autonomously. Key mechanisms "
        "include heartbeat-based failure detection, SPF recalculation triggered by topology changes, and convergence. "
        "Real-world protocols with self-healing include OSPF, BGP, MPLS Fast Reroute, and SDN-based recovery."
    )

    # ---- 6. SYSTEM ARCHITECTURE ----
    pdf.add_page()
    pdf.section_title("6", "System Architecture")
    pdf.body_text("The project follows a layered architecture with clear separation of concerns:")
    pdf.add_table(
        ["Layer", "Modules", "Responsibility"],
        [
            ["UI Layer", "main.py", "User interaction, CLI menu"],
            ["Simulation", "traffic.py, visualization.py", "Packet flow, visual rendering"],
            ["Network Core", "graph.py, routing.py, failure.py", "Data model, algorithms, failures"],
            ["Utility", "logger.py", "Centralized logging"],
        ],
        col_widths=[35, 65, 90]
    )
    pdf.add_image_centered(images["architecture"], w=155)

    # ---- 7. PROJECT STRUCTURE ----
    pdf.section_title("7", "Project Structure")
    pdf.add_image_centered(images["structure"], w=120)
    pdf.body_text("Total Lines of Code: ~1,269 lines across 9 Python source files.")

    # ---- 8. MODULE ANALYSIS ----
    pdf.add_page()
    pdf.section_title("8", "Detailed Module-by-Module Analysis")

    pdf.sub_title("8.1 utils/logger.py - Centralized Logging (57 lines)")
    pdf.body_text(
        "Provides a shared logger that writes timestamped messages to both the console and network.log. "
        "Uses Python's logging module with a StreamHandler (INFO+) and FileHandler (DEBUG+). "
        "Implements the Singleton pattern via a _configured flag to prevent duplicate handlers. "
        "Every module calls get_logger('ModuleName') to obtain a named logger."
    )

    pdf.sub_title("8.2 network/graph.py - Network Graph Model (238 lines)")
    pdf.body_text(
        "The core data model representing the network as a weighted undirected graph. Uses an adjacency list "
        "(Dict[str, Dict[str, float]]) for O(1) neighbour lookup. Maintains two sets: _failed_nodes and "
        "_failed_edges for failure tracking. The critical method get_active_neighbours() returns only alive "
        "neighbours, making all routing algorithms automatically failure-aware."
    )
    pdf.body_text(
        "Key methods: add_node(), remove_node(), add_edge(), remove_edge(), fail_node(), fail_edge(), "
        "restore_node(), restore_edge(), restore_all(), generate_random(). The remove_node() method also "
        "cleans up all connected edges and failure records."
    )

    pdf.sub_title("8.3 network/routing.py - Routing Algorithms (232 lines)")
    pdf.body_text(
        "Implements three shortest-path algorithms: Dijkstra (greedy, min-heap), Bellman-Ford (iterative "
        "relaxation with negative cycle detection), and A* (heuristic-guided, defaults to zero heuristic). "
        "All algorithms use get_active_neighbours() to automatically skip failed components. "
        "A shared _reconstruct() helper walks the predecessor map to build the final path."
    )

    pdf.sub_title("8.4 network/failure.py - Failure Engine (115 lines)")
    pdf.body_text(
        "Provides manual failure triggers (trigger_node_failure, trigger_edge_failure) and random failure "
        "generators (random_node_failure, random_edge_failure) using Bernoulli trials. Also provides "
        "restoration helpers (restore_node, restore_edge, restore_all) for healing."
    )

    pdf.sub_title("8.5 simulation/traffic.py - Packet Simulation (129 lines)")
    pdf.body_text(
        "The heart of the self-healing mechanism. send_packet() computes the initial path, then walks "
        "hop-by-hop. At each hop, it recomputes the path from the current node and checks if the next "
        "hop is alive. If a failure is detected mid-transit, it automatically reroutes. Reports original "
        "vs rerouted path costs and overhead."
    )

    pdf.sub_title("8.6 simulation/visualization.py - Graph Visualization (153 lines)")
    pdf.body_text(
        "Uses networkx for spring layout computation and matplotlib for rendering. Colour-codes nodes "
        "(blue=active, red=failed, green=path) and edges (grey=active, red-dashed=failed, green=path). "
        "Includes edge weight labels and a custom legend."
    )

    pdf.sub_title("8.7 main.py - CLI Entry Point (275 lines)")
    pdf.body_text(
        "Menu-driven interface with 11 options: create sample network, add/remove nodes and edges, "
        "simulate failures, restore failures, send packets, generate random networks, visualize, and "
        "show topology. Each action is wrapped in try/except for graceful error handling."
    )

    # ---- 9. ALGORITHMS ----
    pdf.add_page()
    pdf.section_title("9", "Algorithms Used")
    pdf.add_table(
        ["Algorithm", "Time", "Space", "Neg. Weights", "Heuristic", "Real Protocol"],
        [
            ["Dijkstra", "O((V+E)logV)", "O(V)", "No", "No", "OSPF"],
            ["Bellman-Ford", "O(V*E)", "O(V)", "Yes", "No", "RIP"],
            ["A*", "O((V+E)logV)*", "O(V)", "No", "Yes", "SDN"],
        ],
        col_widths=[30, 33, 20, 27, 27, 33]
    )
    pdf.add_image_centered(images["algo_compare"], w=150)

    pdf.sub_title("Dijkstra's Algorithm")
    pdf.body_text(
        "Maintains a min-heap priority queue keyed by tentative distance. Pops the closest unvisited node, "
        "relaxes its edges, and pushes improved distances. Stops when destination is popped (early termination). "
        "Cannot handle negative weights. Used in OSPF for link-state routing."
    )
    pdf.sub_title("Bellman-Ford Algorithm")
    pdf.body_text(
        "Relaxes all edges V-1 times. Includes early termination if no updates occur. Detects negative "
        "cycles with one additional pass. Slower than Dijkstra but handles negative weights. Used in RIP."
    )
    pdf.sub_title("A* Search")
    pdf.body_text(
        "Same as Dijkstra but priority is f(n) = g(n) + h(n), where g is actual cost and h is heuristic "
        "estimate. Defaults to h=0 (degenerates to Dijkstra). Optimal with admissible heuristic."
    )

    # ---- 10. DATA STRUCTURES ----
    pdf.section_title("10", "Data Structures Used")
    pdf.add_table(
        ["Data Structure", "Where Used", "Purpose"],
        [
            ["Dict (adjacency list)", "graph.py", "O(1) neighbour lookup"],
            ["Set", "graph.py", "O(1) failure state check"],
            ["Min-Heap", "routing.py", "O(log n) priority queue"],
            ["List", "routing.py", "Edge lists, path sequences"],
            ["Dict", "routing.py", "Distance & predecessor maps"],
            ["Dict", "traffic.py", "Algorithm dispatch table"],
        ],
        col_widths=[45, 55, 90]
    )

    # ---- 11. NETWORKING CONCEPTS ----
    pdf.add_page()
    pdf.section_title("11", "Networking Concepts Applied")
    pdf.add_table(
        ["Concept", "Implementation in Project"],
        [
            ["Link-State Routing", "Full topology knowledge, Dijkstra SPF (like OSPF)"],
            ["Distance-Vector Routing", "Bellman-Ford iterative updates (like RIP)"],
            ["Adjacency List Model", "Standard sparse graph representation"],
            ["Weighted Links", "Edge weights = latency/cost metric"],
            ["Undirected Links", "Symmetric bandwidth modelling"],
            ["Failure Detection", "State check via get_active_neighbours()"],
            ["Automatic Rerouting", "Path recomputed from current position"],
            ["Graceful Degradation", "Network operates around failures"],
            ["Hop-by-Hop Forwarding", "Sequential node-to-node packet walk"],
            ["Network Convergence", "Instant reconvergence after failures"],
        ],
        col_widths=[55, 135]
    )

    # ---- 12. LIBRARIES ----
    pdf.section_title("12", "Libraries & Dependencies")
    pdf.sub_title("Python Standard Library")
    pdf.add_table(
        ["Module", "Purpose"],
        [
            ["logging", "Industry-standard logging framework"],
            ["random", "Random network generation & failure simulation"],
            ["heapq", "Binary heap for Dijkstra & A* priority queues"],
            ["math", "math.inf for initial distances"],
            ["sys", "System exit"],
            ["time", "Packet delivery delay effect"],
            ["typing", "Type hints for code clarity"],
        ],
        col_widths=[40, 150]
    )
    pdf.sub_title("Third-Party Libraries")
    pdf.add_table(
        ["Library", "Version", "Purpose"],
        [
            ["networkx", ">=3.0", "Graph layout computation & drawing utilities"],
            ["matplotlib", ">=3.7", "Visual rendering of network graphs"],
        ],
        col_widths=[40, 40, 110]
    )
    pdf.body_text(
        "Important: The project does NOT use networkx for the core graph model. The NetworkGraph class is a "
        "custom implementation using Python dictionaries and sets. networkx is only used in visualization.py."
    )

    # ---- 13. WORKFLOW ----
    pdf.add_page()
    pdf.section_title("13", "Workflow & Execution Flow")
    pdf.sub_title("13.1 Sample Network Topology")
    pdf.add_image_centered(images["topology"], w=140)

    pdf.sub_title("13.2 Self-Healing Packet Delivery Flowchart")
    pdf.add_image_centered(images["flowchart"], w=130)

    pdf.sub_title("13.3 Data Flow Between Modules")
    pdf.add_image_centered(images["dataflow"], w=155)

    # ---- 14. SELF-HEALING DEEP DIVE ----
    pdf.add_page()
    pdf.section_title("14", "Self-Healing Mechanism - Deep Dive")
    pdf.body_text(
        "Self-healing means: when a network failure is detected during packet delivery, the system automatically "
        "recomputes the route from the current position without any manual intervention."
    )
    pdf.sub_title("How It Works")
    pdf.bullet("Pre-Delivery: Compute shortest path from source to destination")
    pdf.bullet("At Each Hop: Recompute path from current node to destination")
    pdf.bullet("Failure Check: Verify next hop is alive via get_active_neighbours()")
    pdf.bullet("On Failure: Set rerouted flag, loop back to recompute from current node")
    pdf.bullet("Result: Packet delivered via alternative path, overhead reported")
    pdf.ln(3)
    pdf.sub_title("Before vs After Failure - Visual Comparison")
    pdf.add_image_centered(images["before_after"], w=175)
    pdf.sub_title("Comparison with Real Protocols")
    pdf.add_table(
        ["Feature", "This System", "OSPF", "MPLS Fast Reroute"],
        [
            ["Detection", "State check", "Hello packets", "BFD"],
            ["Recovery Time", "Instant (sim)", "Seconds", "Milliseconds"],
            ["Scope", "From current node", "Network-wide", "Pre-computed backup"],
            ["Computation", "On-demand", "SPF tree", "Pre-computed"],
        ],
        col_widths=[35, 45, 50, 60]
    )

    # ---- 15. VISUALIZATION ----
    pdf.section_title("15", "Visualization System")
    pdf.body_text(
        "Uses Fruchterman-Reingold force-directed layout (spring_layout with seed=42 for reproducibility). "
        "Nodes repel each other like charged particles while edges attract connected nodes like springs."
    )
    pdf.add_table(
        ["Element", "Colour", "Meaning"],
        [
            ["Active Node", "Dodgerblue (circle)", "Operational router"],
            ["Failed Node", "Red (circle, 70% opacity)", "Router is down"],
            ["Path Node", "Limegreen (larger circle)", "Part of active path"],
            ["Active Link", "Grey (solid line)", "Operational link"],
            ["Failed Link", "Red (dashed line)", "Link is down"],
            ["Path Link", "Limegreen (thick line)", "Part of highlighted path"],
        ],
        col_widths=[40, 65, 85]
    )

    # ---- 16. TESTING ----
    pdf.section_title("16", "Testing & Validation")
    pdf.add_table(
        ["Test Case", "Expected Result", "Status"],
        [
            ["Dijkstra R1->R6", "Path R1-R2-R5-R6, Cost=4.0", "PASS"],
            ["Bellman-Ford R1->R6", "Cost=4.0 (matches Dijkstra)", "PASS"],
            ["A* R1->R6", "Cost=4.0 (matches Dijkstra)", "PASS"],
            ["Packet before failure", "Delivered successfully", "PASS"],
            ["Packet after R5 failure", "Delivered via reroute", "PASS"],
            ["Route avoids R5", "R5 not in new path", "PASS"],
            ["Restore all", "Original path restored", "PASS"],
        ],
        col_widths=[50, 80, 60]
    )

    # ---- 17. SAMPLE OUTPUT ----
    pdf.add_page()
    pdf.section_title("17", "Sample Output")
    pdf.sub_title("Before Failure")
    pdf.code_block(
        "============================================================\n"
        "  [PACKET] SENDING:  R1  -->  R6  (algo=dijkstra)\n"
        "============================================================\n"
        "  Original path : R1 -> R2 -> R5 -> R6  (cost=4.0)\n"
        "    Hop: R1 -> R2  (link cost=2)\n"
        "    Hop: R2 -> R5  (link cost=1)\n"
        "    Hop: R5 -> R6  (link cost=1)\n"
        "\n"
        "  [DELIVERED]  R1->R2->R5->R6  (total cost=4.0)\n"
        "============================================================"
    )
    pdf.sub_title("After R5 Failure (Self-Healed)")
    pdf.code_block(
        "============================================================\n"
        "  [PACKET] SENDING:  R1  -->  R6  (algo=dijkstra)\n"
        "============================================================\n"
        "  Original path : R1 -> R2 -> R3 -> R6  (cost=7.0)\n"
        "    Hop: R1 -> R2  (link cost=2)\n"
        "    Hop: R2 -> R3  (link cost=3)\n"
        "    Hop: R3 -> R6  (link cost=2)\n"
        "\n"
        "  [DELIVERED]  R1->R2->R3->R6  (total cost=7.0)\n"
        "============================================================"
    )

    # ---- 18. COMPLEXITY ----
    pdf.section_title("18", "Complexity Analysis")
    pdf.add_table(
        ["Operation", "Time Complexity", "Notes"],
        [
            ["Add Node", "O(1)", "Dictionary insertion"],
            ["Add Edge", "O(1)", "Dictionary insertion"],
            ["Remove Node", "O(degree)", "Update all neighbours"],
            ["Dijkstra", "O((V+E)logV)", "Binary heap"],
            ["Bellman-Ford", "O(V*E)", "With early termination"],
            ["A*", "O((V+E)logV)", "Best case, good heuristic"],
            ["Fail/Restore", "O(1)", "Set add/discard"],
            ["Send Packet", "O(hops * routing)", "Recompute each hop"],
            ["Visualization", "O(V+E)", "Graph build + render"],
        ],
        col_widths=[45, 55, 90]
    )

    # ---- 19. STRENGTHS & LIMITATIONS ----
    pdf.add_page()
    pdf.section_title("19", "Strengths & Limitations")
    pdf.sub_title("Strengths")
    pdf.bullet("Modular design with clean separation of concerns")
    pdf.bullet("Three routing algorithms for comparison and learning")
    pdf.bullet("Self-healing: autonomous fault recovery")
    pdf.bullet("Colour-coded visualization for immediate understanding")
    pdf.bullet("Comprehensive logging (full audit trail)")
    pdf.bullet("Complete type hints for readability and IDE support")
    pdf.bullet("Minimal dependencies (only 2 external packages)")
    pdf.bullet("Random network generation for quick demos")
    pdf.ln(3)
    pdf.sub_title("Limitations")
    pdf.bullet("Simulation, not real network - no actual traffic or routers")
    pdf.bullet("Centralized computation - not distributed across routers")
    pdf.bullet("No bandwidth/QoS modelling - only considers link cost")
    pdf.bullet("Static link weights - don't change with traffic load")
    pdf.bullet("Zero heuristic for A* - degenerates to Dijkstra")
    pdf.bullet("CLI only - no graphical user interface")

    # ---- 20. FUTURE SCOPE ----
    pdf.section_title("20", "Future Scope")
    pdf.add_table(
        ["#", "Enhancement"],
        [
            ["1", "Web-based dashboard with real-time graph updates"],
            ["2", "Distributed simulation (each router as independent agent)"],
            ["3", "Dynamic link weights based on traffic load"],
            ["4", "QoS support: bandwidth constraints, packet priorities"],
            ["5", "Event-driven simulation with concurrent failures"],
            ["6", "Actual OSPF/RIP protocol message exchange simulation"],
            ["7", "Machine learning for failure prediction"],
            ["8", "Multi-path routing (ECMP)"],
            ["9", "Network metrics: convergence time, packet loss rate"],
            ["10", "Integration with Mininet/GNS3"],
        ],
        col_widths=[15, 175]
    )

    # ---- 21. CONCLUSION ----
    pdf.section_title("21", "Conclusion")
    pdf.body_text(
        "The Self-Healing Network System successfully demonstrates the fundamental principles of network fault "
        "tolerance through an elegant Python simulation. By modelling the network as a weighted undirected graph "
        "and implementing three classic shortest-path algorithms (Dijkstra, Bellman-Ford, and A*), the system "
        "provides a comprehensive platform for understanding network routing."
    )
    pdf.body_text(
        "The core self-healing mechanism - automatic path recomputation during hop-by-hop packet delivery - "
        "effectively simulates how real networks recover from failures autonomously. The project's modular "
        "architecture, comprehensive logging, interactive CLI, and visual rendering make it an excellent "
        "educational tool."
    )
    pdf.body_text(
        "With approximately 1,269 lines of well-documented Python code and only two external dependencies, "
        "the project achieves a remarkable balance between simplicity and functionality, making it accessible "
        "to students while remaining extensible for advanced exploration."
    )

    # ---- 22. REFERENCES ----
    pdf.add_page()
    pdf.section_title("22", "References")
    refs = [
        '[1] Dijkstra, E. W. (1959). "A note on two problems in connexion with graphs." Numerische Mathematik.',
        '[2] Bellman, R. (1958). "On a routing problem." Quarterly of Applied Mathematics.',
        '[3] Hart, P. E., et al. (1968). "A Formal Basis for the Heuristic Determination of Minimum Cost Paths." IEEE.',
        '[4] Moy, J. (1998). "OSPF Version 2." RFC 2328, IETF.',
        '[5] Malkin, G. (1998). "RIP Version 2." RFC 2453, IETF.',
        '[6] Tanenbaum, A. S. & Wetherall, D. J. (2011). Computer Networks (5th ed.). Pearson.',
        '[7] Kurose, J. F. & Ross, K. W. (2017). Computer Networking: A Top-Down Approach (7th ed.). Pearson.',
        '[8] NetworkX Documentation: https://networkx.org/',
        '[9] Matplotlib Documentation: https://matplotlib.org/',
        '[10] Python logging Module: https://docs.python.org/3/library/logging.html',
    ]
    pdf.set_font("Helvetica", "", 10)
    for ref in refs:
        pdf.multi_cell(0, 6, ref)
        pdf.ln(1)

    # ---- SAVE ----
    out_path = os.path.join(os.path.dirname(__file__), "Self_Healing_Network_Report.pdf")
    pdf.output(out_path)
    print(f"\n  [OK] PDF saved to: {out_path}")
    return out_path


# ============================================================================
# MAIN
# ============================================================================
if __name__ == "__main__":
    print("  Generating diagrams...")
    imgs = {
        "architecture": fig_architecture(),
        "topology": fig_sample_topology(),
        "before_after": fig_before_after_failure(),
        "algo_compare": fig_algo_comparison(),
        "flowchart": fig_selfheal_flowchart(),
        "structure": fig_project_structure(),
        "dataflow": fig_data_flow(),
    }
    print(f"  {len(imgs)} diagrams generated in {OUT_DIR}")
    print("  Building PDF...")
    pdf_path = build_pdf(imgs)
    print(f"  Done! Open: {pdf_path}")
