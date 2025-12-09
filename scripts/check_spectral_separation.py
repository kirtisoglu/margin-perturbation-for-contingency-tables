"""
Check if the Fiedler vector (2nd eigenvector of Laplacian) separates 
the Core (55 nodes) from the Extra (10 nodes).
"""
import numpy as np
import networkx as nx
from networkx.algorithms import isomorphism
from table import Table
from analyze_structure import analyze_fiber_structure
import matplotlib.pyplot as plt

def main():
    print("=" * 60)
    print("SPECTRAL SEPARATION CHECK (Unweighted)")
    print("=" * 60)
    
    # 1. Build Graphs
    print("Building Fiber 1 (Target, 55 nodes)...")
    T1 = Table(3, 3, [3, 3, 3], [3, 3, 3])
    _, G1, _ = analyze_fiber_structure(T1, "Fiber 1")
    
    print("Building Fiber 2 (Source, 65 nodes)...")
    T2 = Table(3, 3, [4, 3, 3], [4, 3, 3])
    _, G2, _ = analyze_fiber_structure(T2, "Fiber 2")
    
    # 2. Identify Core vs Extra Nodes (Ground Truth)
    print("Identifying Core vs Extra nodes...")
    GM = isomorphism.GraphMatcher(G2, G1)
    mapping = None
    nodes_g1 = list(G1.nodes())
    
    # Find induced mapping (reuse logic)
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
    
    # 3. Compute Fiedler Vector
    print("Computing Fiedler Vector (Eigenvector of 2nd smallest eigenvalue)...")
    L = nx.normalized_laplacian_matrix(G2).todense()
    eigenvalues, eigenvectors = np.linalg.eigh(L)
    
    # Sort eigenvalues and vectors
    idx = eigenvalues.argsort()
    eigenvalues = eigenvalues[idx]
    eigenvectors = eigenvectors[:, idx]
    
    fiedler_vector = np.array(eigenvectors[:, 1]).flatten()
    
    # 4. Analyze Separation
    core_vals = [fiedler_vector[n] for n in core_nodes]
    extra_vals = [fiedler_vector[n] for n in extra_nodes]
    
    print(f"\nFiedler Vector Values:")
    print(f"Core (55) - Mean: {np.mean(core_vals):.4f}, Std: {np.std(core_vals):.4f}")
    print(f"Extra (10) - Mean: {np.mean(extra_vals):.4f}, Std: {np.std(extra_vals):.4f}")
    
    min_core, max_core = min(core_vals), max(core_vals)
    min_extra, max_extra = min(extra_vals), max(extra_vals)
    
    print(f"Core Range: [{min_core:.4f}, {max_core:.4f}]")
    print(f"Extra Range: [{min_extra:.4f}, {max_extra:.4f}]")
    
    # Check overlap
    if max_extra < min_core:
        print("\n-> PERFECT SEPARATION! (Extra < Core)")
        print(f"Cut Threshold: {(max_extra + min_core)/2:.4f}")
    elif max_core < min_extra:
        print("\n-> PERFECT SEPARATION! (Core < Extra)")
        print(f"Cut Threshold: {(max_core + min_extra)/2:.4f}")
    else:
        print("\n-> OVERLAP DETECTED. Unweighted Laplacian does NOT perfectly separate them.")
        # Calculate overlap
        overlap_min = max(min_core, min_extra)
        overlap_max = min(max_core, max_extra)
        print(f"Overlap Range: [{overlap_min:.4f}, {overlap_max:.4f}]")

if __name__ == "__main__":
    main()
