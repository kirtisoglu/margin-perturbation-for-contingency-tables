"""
Analyze neighbors and moves for the 10 extra nodes in Fiber 2.
"""
import numpy as np
import networkx as nx
from networkx.algorithms import isomorphism
from table import Table
from analyze_structure import analyze_fiber_structure

def main():
    print("=" * 60)
    print("ANALYSIS OF MOVES FOR THE 10 EXTRA NODES")
    print("=" * 60)
    
    # 1. Build Graphs
    print("Building Fiber 1 (Target, 55 nodes)...")
    T1 = Table(3, 3, [3, 3, 3], [3, 3, 3])
    _, G1, _ = analyze_fiber_structure(T1, "Fiber 1")
    
    print("Building Fiber 2 (Source, 65 nodes)...")
    T2 = Table(3, 3, [4, 3, 3], [4, 3, 3])
    _, G2, keys2 = analyze_fiber_structure(T2, "Fiber 2")
    
    # 2. Find Mapping to identify extra nodes
    print("Finding induced subgraph mapping...")
    GM = isomorphism.GraphMatcher(G2, G1)
    
    mapping = None
    nodes_g1 = list(G1.nodes())
    
    for cand_mapping in GM.subgraph_isomorphisms_iter():
        map_g1_to_g2 = {v: k for k, v in cand_mapping.items()}
        is_induced = True
        for i in range(len(nodes_g1)):
            for j in range(i + 1, len(nodes_g1)):
                u, v = nodes_g1[i], nodes_g1[j]
                u_mapped, v_mapped = map_g1_to_g2[u], map_g1_to_g2[v]
                has_edge_g1 = G1.has_edge(u, v)
                has_edge_g2 = G2.has_edge(u_mapped, v_mapped)
                if not has_edge_g1 and has_edge_g2:
                    is_induced = False
                    break
            if not is_induced:
                break
        if is_induced:
            mapping = map_g1_to_g2
            break
            
    if not mapping:
        print("Could not find induced mapping.")
        return

    # 3. Extract Extra Nodes
    g2_nodes_in_image = set(mapping.values())
    all_g2_nodes = set(G2.nodes())
    extra_nodes = sorted(list(all_g2_nodes - g2_nodes_in_image))
    
    print(f"Identified {len(extra_nodes)} extra nodes.")
    print("-" * 60)
    
    # 4. Analyze Neighbors and Moves
    for i, node_idx in enumerate(extra_nodes):
        current_key = keys2[node_idx]
        current_table = np.array(current_key).reshape(3, 3)
        
        degree = G2.degree(node_idx)
        neighbors = list(G2.neighbors(node_idx))
        
        print(f"\nNode {node_idx} (Extra Node #{i+1}) - Degree {degree}")
        print("Current Table:")
        print(current_table)
        print("\nNeighbors and Moves:")
        
        for n_idx in neighbors:
            neighbor_key = keys2[n_idx]
            neighbor_table = np.array(neighbor_key).reshape(3, 3)
            
            # Calculate Move: Neighbor - Current
            move = neighbor_table - current_table
            
            # Check if neighbor is Core or Extra
            n_type = "EXTRA" if n_idx in extra_nodes else "CORE "
            
            print(f"  -> Neighbor {n_idx} ({n_type}):")
            # Print side by side: Move | Neighbor
            # Format lines
            move_lines = str(move).split('\n')
            neigh_lines = str(neighbor_table).split('\n')
            
            print(f"     Move:                  Neighbor Table:")
            for ml, nl in zip(move_lines, neigh_lines):
                print(f"     {ml}    {nl}")
            print()
            
        print("-" * 60)

if __name__ == "__main__":
    main()
