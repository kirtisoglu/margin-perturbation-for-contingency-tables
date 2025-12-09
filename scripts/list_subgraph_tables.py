"""
List the 55 tables in Fiber 2 that form the subgraph isomorphic to Fiber 1.
"""
import numpy as np
import networkx as nx
from networkx.algorithms import isomorphism
from table import Table
from analyze_structure import analyze_fiber_structure

def main():
    print("=" * 60)
    print("LISTING THE 55 SUBGRAPH TABLES IN FIBER 2")
    print("=" * 60)
    
    # 1. Build Graphs
    print("Building Fiber 1 (Target, 55 nodes)...")
    T1 = Table(3, 3, [3, 3, 3], [3, 3, 3])
    _, G1, keys1 = analyze_fiber_structure(T1, "Fiber 1")
    
    print("Building Fiber 2 (Source, 65 nodes)...")
    T2 = Table(3, 3, [4, 3, 3], [4, 3, 3])
    _, G2, keys2 = analyze_fiber_structure(T2, "Fiber 2")
    
    # 2. Find Mapping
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
            print("Found induced mapping!")
            break
            
    if not mapping:
        print("Could not find induced mapping.")
        return

    # 3. Identify Subgraph Nodes
    subgraph_nodes_indices = sorted(list(mapping.values()))
    
    print(f"Identified {len(subgraph_nodes_indices)} tables in Fiber 2.")
    
    # 4. Write to File
    output_file = "subgraph_tables_fiber2.txt"
    with open(output_file, "w") as f:
        f.write("The 55 Tables in Fiber 2 (Row sums: 4,3,3) that form the subgraph isomorphic to Fiber 1\n")
        f.write("=" * 80 + "\n\n")
        
        for i, idx in enumerate(subgraph_nodes_indices):
            key = keys2[idx]
            arr = np.array(key).reshape(3, 3)
            deg = G2.degree(idx)
            
            f.write(f"Table {i+1} (Node {idx}, Degree {deg}):\n")
            f.write(str(arr))
            f.write("\n" + "-" * 20 + "\n")
            
    print(f"Successfully wrote tables to {output_file}")
    
    # Print first 3 to console
    print("\nFirst 3 tables:")
    for i in range(3):
        idx = subgraph_nodes_indices[i]
        key = keys2[idx]
        arr = np.array(key).reshape(3, 3)
        print(f"Table {i+1}:")
        print(arr)
        print("-" * 20)

if __name__ == "__main__":
    main()
