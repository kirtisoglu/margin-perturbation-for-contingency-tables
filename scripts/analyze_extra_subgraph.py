"""
Analyze the induced subgraph formed by the 10 extra nodes in Fiber 2.
"""
import numpy as np
import networkx as nx
from networkx.algorithms import isomorphism
from table import Table
from analyze_structure import analyze_fiber_structure

def main():
    print("=" * 60)
    print("ANALYZING INDUCED SUBGRAPH OF THE 10 EXTRA NODES")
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
    
    # 4. Create Induced Subgraph
    H = G2.subgraph(extra_nodes)
    
    print("\n" + "=" * 60)
    print("SUBGRAPH PROPERTIES")
    print("=" * 60)
    print(f"Nodes: {H.number_of_nodes()}")
    print(f"Edges: {H.number_of_edges()}")
    print(f"Connected? {nx.is_connected(H)}")
    if nx.is_connected(H):
        print(f"Diameter: {nx.diameter(H)}")
    else:
        print(f"Components: {nx.number_connected_components(H)}")
        
    print("\nDegree Sequence (in this subgraph):")
    degrees = sorted([d for n, d in H.degree()])
    print(degrees)
    
    print("\nEdges (Node Indices in Fiber 2):")
    for u, v in H.edges():
        print(f"  {u} -- {v}")
        
    # Check for isomorphism with common graphs
    if nx.is_isomorphic(H, nx.cycle_graph(10)):
        print("\n-> It is a Cycle Graph C_10!")
    elif nx.is_isomorphic(H, nx.path_graph(10)):
        print("\n-> It is a Path Graph P_10!")
    elif nx.is_isomorphic(H, nx.petersen_graph()):
        print("\n-> It is the Petersen Graph!")
    else:
        print("\n-> It is a generic graph (not C_10, P_10, or Petersen).")

if __name__ == "__main__":
    main()
