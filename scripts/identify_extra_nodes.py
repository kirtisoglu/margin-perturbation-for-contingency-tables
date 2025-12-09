"""
Identify the 10 extra nodes in Fiber 2 that are not in Fiber 1.
Print aligned degree sequences and the extra tables.
"""
import numpy as np
import networkx as nx
from networkx.algorithms import isomorphism
from table import Table
from analyze_structure import analyze_fiber_structure

def main():
    print("=" * 60)
    print("IDENTIFYING EXTRA 10 NODES")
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
    # GM(G2, G1) checks if G1 is a subgraph of G2
    GM = isomorphism.GraphMatcher(G2, G1)
    
    mapping = None
    
    # Iterate to find an induced mapping
    # Note: We reuse the logic from check_subgraph.py but simpler since we know it exists
    nodes_g1 = list(G1.nodes())
    
    for cand_mapping in GM.subgraph_isomorphisms_iter():
        # cand_mapping: G2_node -> G1_node
        # Reverse it: G1_node -> G2_node
        map_g1_to_g2 = {v: k for k, v in cand_mapping.items()}
        
        is_induced = True
        for i in range(len(nodes_g1)):
            for j in range(i + 1, len(nodes_g1)):
                u, v = nodes_g1[i], nodes_g1[j]
                u_mapped, v_mapped = map_g1_to_g2[u], map_g1_to_g2[v]
                
                has_edge_g1 = G1.has_edge(u, v)
                has_edge_g2 = G2.has_edge(u_mapped, v_mapped)
                
                # Induced condition: Edge in G2 <==> Edge in G1
                # Subgraph iso guarantees: Edge in G1 ==> Edge in G2
                # So we only need to check: Edge in G2 ==> Edge in G1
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
        print("Could not find induced mapping (unexpected).")
        return

    # 3. Identify Extra Nodes
    g2_nodes_in_image = set(mapping.values())
    all_g2_nodes = set(G2.nodes())
    extra_nodes = list(all_g2_nodes - g2_nodes_in_image)
    
    print(f"Found {len(extra_nodes)} extra nodes.")
    
    # 4. Prepare Aligned Degree Sequences
    # Sort G1 nodes by degree for readability
    g1_nodes_sorted = sorted(G1.nodes(), key=lambda n: G1.degree(n))
    
    # Sequence 1: Degrees of G1 nodes
    seq1 = [G1.degree(n) for n in g1_nodes_sorted]
    # Pad with 0 or - for the extra 10 slots to match length? Or just list 55.
    
    # Sequence 2: Degrees of corresponding G2 nodes + Extra nodes
    # First 55: degrees of mapped nodes
    seq2_mapped = [G2.degree(mapping[n]) for n in g1_nodes_sorted]
    # Last 10: degrees of extra nodes (sorted by degree)
    extra_nodes_sorted = sorted(extra_nodes, key=lambda n: G2.degree(n))
    seq2_extra = [G2.degree(n) for n in extra_nodes_sorted]
    
    seq2_full = seq2_mapped + seq2_extra
    
    print("\n" + "=" * 60)
    print("ALIGNED DEGREE SEQUENCES")
    print("=" * 60)
    print("Format: [First 55 nodes (matched)] + [Last 10 nodes (extra)]")
    
    print(f"\nFiber 1 (55 nodes):")
    print(seq1)
    
    print(f"\nFiber 2 (65 nodes) - Aligned:")
    print(f"Matched Part ({len(seq2_mapped)}): {seq2_mapped}")
    print(f"Extra Part   ({len(seq2_extra)}):   {seq2_extra}")
    print(f"Full Sequence: {seq2_full}")
    
    # 5. Print Extra Tables
    print("\n" + "=" * 60)
    print("THE 10 EXTRA TABLES")
    print("=" * 60)
    
    for i, node_idx in enumerate(extra_nodes_sorted):
        key = keys2[node_idx]
        arr = np.array(key).reshape(3, 3)
        deg = G2.degree(node_idx)
        print(f"Table {i+1} (Degree {deg}):")
        print(arr)
        print("-" * 20)

if __name__ == "__main__":
    main()
