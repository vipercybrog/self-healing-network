"""Quick non-interactive smoke test for the self-healing network system."""
import sys, os
# Ensure the project root is on the path
sys.path.insert(0, os.path.dirname(__file__))

from network.graph import NetworkGraph
from network.routing import dijkstra, bellman_ford, astar
from network.failure import trigger_node_failure, trigger_edge_failure, restore_all
from simulation.traffic import send_packet

def main():
    # Build sample network
    g = NetworkGraph()
    for u, v, w in [
        ("R1","R2",2), ("R2","R3",3), ("R1","R4",4),
        ("R2","R5",1), ("R3","R6",2), ("R4","R5",5),
        ("R5","R6",1), ("R5","R7",3),
    ]:
        g.add_edge(u, v, w)

    print(g)

    # Test Dijkstra
    result = dijkstra(g, "R1", "R6")
    assert result is not None, "Dijkstra should find a path"
    cost, path = result
    print(f"\nDijkstra R1->R6: cost={cost}, path={path}")
    assert path == ["R1", "R2", "R5", "R6"], f"Unexpected path: {path}"
    assert cost == 4.0, f"Unexpected cost: {cost}"

    # Test Bellman-Ford
    result2 = bellman_ford(g, "R1", "R6")
    assert result2 is not None
    print(f"Bellman-Ford R1->R6: cost={result2[0]}, path={result2[1]}")
    assert result2[0] == 4.0

    # Test A*
    result3 = astar(g, "R1", "R6")
    assert result3 is not None
    print(f"A* R1->R6: cost={result3[0]}, path={result3[1]}")
    assert result3[0] == 4.0

    # Test send_packet
    print("\n--- Sending packet before failure ---")
    ok = send_packet(g, "R1", "R6")
    assert ok

    # Fail node R5
    trigger_node_failure(g, "R5")
    print("\n--- Sending packet AFTER R5 failure ---")
    ok2 = send_packet(g, "R1", "R6")
    assert ok2

    # Verify the new route avoids R5
    result_after = dijkstra(g, "R1", "R6")
    assert result_after is not None
    assert "R5" not in result_after[1], "R5 should be avoided"
    print(f"Route after failure: {result_after[1]}")

    # Restore all
    restore_all(g)
    result_restored = dijkstra(g, "R1", "R6")
    assert result_restored[1] == ["R1", "R2", "R5", "R6"]
    print(f"Route after restore: {result_restored[1]}")

    print("\n[OK] ALL TESTS PASSED!")

if __name__ == "__main__":
    main()
