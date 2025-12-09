"""
Analyze the pair Fiber(2,2) and Fiber(3,3).
User Definition: "margin 3,3" -> 2x2 table with row sums [3,3] and col sums [3,3].
1. Check if Fiber(2,2) is an induced subgraph of Fiber(3,3).
2. Check spectral separation of the extra nodes.
"""
import numpy as np
import networkx as nx
from networkx.algorithms import isomorphism
from table import Table
from analyze_structure import analyze_fiber_structure

def main():
    print("=" * 60)
    print("ANALYZING PAIR: Fiber(2,2) vs Fiber(3,3)")
    print("=" * 60)
    
    # 1. Build Graphs
    print("Building Fiber 1 (2x2, margins 2)...")
    # 2x2 table, row_sums=[2,2], col_sums=[2,2]
    T1 = Table(2, 2, [2, 2], [2, 2])
    _, G1, _ = analyze_fiber_structure(T1, "Fiber 1")
    
    print("Building Fiber 2 (2x2, margins 3)...")
    # 2x2 table, row_sums=[3,3], col_sums=[3,3]
    T2 = Table(2, 2, [3, 3], [3, 3])
    _, G2, _ = analyze_fiber_structure(T2, "Fiber 2")
    
    # 2. Subgraph Isomorphism Check
    print("\nChecking Induced Subgraph Isomorphism...")
    GM = isomorphism.GraphMatcher(G2, G1)
    
    mapping = None
    nodes_g1 = list(G1.nodes())
    
    # Search for induced mapping
    count = 0
    for cand_mapping in GM.subgraph_isomorphisms_iter():
        count += 1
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
            print(f"FOUND INDUCED MAPPING! (Checked {count} mappings)")
            break
            
        if count > 5000:
            print("Checked 5000 mappings, stopping search.")
            break
            
    if not mapping:
        print("ANSWER: NO (or not found quickly).")
        return
        
    print("ANSWER: YES. Fiber(2,2) is an induced subgraph of Fiber(3,3).")
    
    # 3. Identify Extra Nodes
    core_nodes = set(mapping.values())
    all_nodes = set(G2.nodes())
    extra_nodes = list(all_nodes - core_nodes)
    
    print(f"\nCore Nodes: {len(core_nodes)}")
    print(f"Extra Nodes: {len(extra_nodes)}")
    
    # 4. Spectral Separation Check
    print("\nChecking Spectral Separation (Unweighted Laplacian)...")
    L = nx.normalized_laplacian_matrix(G2).todense()
    eigenvalues, eigenvectors = np.linalg.eigh(L)
    
    # Sort
    idx = eigenvalues.argsort()
    eigenvectors = eigenvectors[:, idx]
    fiedler_vector = np.array(eigenvectors[:, 1]).flatten()
    
    core_vals = [fiedler_vector[n] for n in core_nodes]
    extra_vals = [fiedler_vector[n] for n in extra_nodes]
    
    if core_vals and extra_vals:
        min_core, max_core = min(core_vals), max(core_vals)
        min_extra, max_extra = min(extra_vals), max(extra_vals)
        
        print(f"Core Range: [{min_core:.4f}, {max_core:.4f}]")
        print(f"Extra Range: [{min_extra:.4f}, {max_extra:.4f}]")
        
        if max_extra < min_core:
            print("-> PERFECT SEPARATION! (Extra < Core)")
            print(f"Cut Threshold: {(max_extra + min_core)/2:.4f}")
        elif max_core < min_extra:
            print("-> PERFECT SEPARATION! (Core < Extra)")
            print(f"Cut Threshold: {(max_core + min_extra)/2:.4f}")
        else:
            print("-> OVERLAP DETECTED.")
    else:
        print("One set is empty, cannot check separation.")
        
    # 5. Analyze Extra Subgraph
    if extra_nodes:
        H = G2.subgraph(extra_nodes)
        print("\nExtra Subgraph Properties:")
        print(f"Nodes: {H.number_of_nodes()}")
        print(f"Edges: {H.number_of_edges()}")
        print(f"Connected: {nx.is_connected(H)}")
        print(f"Degree Sequence: {sorted([d for n, d in H.degree()])}")

if __name__ == "__main__":
    main()
