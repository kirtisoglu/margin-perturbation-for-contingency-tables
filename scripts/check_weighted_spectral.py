"""
Check if Weighted Laplacian (using Jaccard Similarity of neighborhoods) 
separates the Core (120) from Extra (20) for Fiber(4,4,4) vs Fiber(5,4,4).
"""
import numpy as np
import networkx as nx
from networkx.algorithms import isomorphism
from table import Table
from analyze_structure import analyze_fiber_structure

def main():
    print("=" * 60)
    print("SPECTRAL SEPARATION CHECK (Weighted: Jaccard)")
    print("=" * 60)
    
    # 1. Build Graphs
    print("Building Fiber 1 (4,4,4)...")
    T1 = Table(3, 3, [4, 4, 4], [4, 4, 4])
    _, G1, _ = analyze_fiber_structure(T1, "Fiber 1")
    
    print("Building Fiber 2 (5,4,4)...")
    T2 = Table(3, 3, [5, 4, 4], [5, 4, 4])
    _, G2, _ = analyze_fiber_structure(T2, "Fiber 2")
    
    # 2. Identify Core vs Extra
    print("Identifying Core vs Extra nodes...")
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
            
    core_nodes = set(mapping.values())
    all_nodes = set(G2.nodes())
    extra_nodes = list(all_nodes - core_nodes)
    
    # 3. Compute Jaccard Weights
    print("Computing Jaccard Weights...")
    for u, v in G2.edges():
        nu = set(G2.neighbors(u))
        nv = set(G2.neighbors(v))
        
        # Jaccard Similarity
        intersection = len(nu & nv)
        union = len(nu | nv)
        
        if union > 0:
            weight = intersection / union
        else:
            weight = 0
            
        G2[u][v]['weight'] = weight
        
    # 4. Compute Weighted Laplacian Eigenvectors
    print("Computing Fiedler Vector of Weighted Laplacian...")
    L = nx.normalized_laplacian_matrix(G2, weight='weight').todense()
    eigenvalues, eigenvectors = np.linalg.eigh(L)
    
    # Sort
    idx = eigenvalues.argsort()
    eigenvectors = eigenvectors[:, idx]
    fiedler_vector = np.array(eigenvectors[:, 1]).flatten()
    
    # 5. Check Separation
    core_vals = [fiedler_vector[n] for n in core_nodes]
    extra_vals = [fiedler_vector[n] for n in extra_nodes]
    
    min_core, max_core = min(core_vals), max(core_vals)
    min_extra, max_extra = min(extra_vals), max(extra_vals)
    
    print(f"\nWeighted Fiedler Vector:")
    print(f"  Core: [{min_core:.4f}, {max_core:.4f}]")
    print(f"  Extra: [{min_extra:.4f}, {max_extra:.4f}]")
    
    if max_extra < min_core:
        print("-> PERFECT SEPARATION! (Extra < Core)")
        print(f"Cut Threshold: {(max_extra + min_core)/2:.4f}")
    elif max_core < min_extra:
        print("-> PERFECT SEPARATION! (Core < Extra)")
        print(f"Cut Threshold: {(max_core + min_extra)/2:.4f}")
    else:
        print("-> OVERLAP DETECTED.")

if __name__ == "__main__":
    main()
