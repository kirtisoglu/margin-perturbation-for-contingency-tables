"""
Check if Fiber 1 (smaller) is an induced subgraph of Fiber 2 (larger).
"""
import networkx as nx
from table import Table
from analyze_structure import analyze_fiber_structure
from networkx.algorithms import isomorphism

def main():
    print("=" * 60)
    print("SUBGRAPH ISOMORPHISM CHECK")
    print("=" * 60)
    
    # 1. Build Graphs
    print("Building Fiber 1 (Target, 55 nodes)...")
    T1 = Table(3, 3, [3, 3, 3], [3, 3, 3])
    _, G1, _ = analyze_fiber_structure(T1, "Fiber 1")
    
    print("Building Fiber 2 (Source, 65 nodes)...")
    T2 = Table(3, 3, [4, 3, 3], [4, 3, 3])
    _, G2, _ = analyze_fiber_structure(T2, "Fiber 2")
    
    # 2. Degree Sequence Check (Necessary Condition)
    # For G1 to be an induced subgraph of G2, for every node v in G1, 
    # there must be a corresponding node u in G2 such that degree(v) <= degree(u).
    # Actually, for induced subgraph, the degrees in the subgraph must match exactly the degrees in G1.
    # BUT, the degree of a node in the subgraph is <= its degree in the original graph G2.
    # So, condition: The sorted degree sequence of G1 must be dominated by the sorted degree sequence of some subset of G2.
    # A simpler necessary condition: Max degree of G1 <= Max degree of G2.
    
    d1 = sorted([d for n, d in G1.degree()], reverse=True)
    d2 = sorted([d for n, d in G2.degree()], reverse=True)
    
    print(f"\nMax Degree G1: {d1[0]}")
    print(f"Max Degree G2: {d2[0]}")
    
    if d1[0] > d2[0]:
        print("Impossible: Fiber 1 has a higher max degree than Fiber 2.")
        return

    # 3. Check Induced Subgraph Isomorphism using VF2
    # We want to know if G1 is isomorphic to an induced subgraph of G2.
    # Note: NetworkX GraphMatcher.subgraph_is_isomorphic() checks for *non-induced* subgraph isomorphism by default?
    # No, let's check the docs behavior or assume standard subgraph isomorphism.
    # Wait, the user asked "remove 10 nodes... get exactly the same graph".
    # This implies INDUCED subgraph.
    # If we just take a subset of nodes, the edges are fixed by G2.
    
    print("\nRunning VF2 Algorithm for Subgraph Isomorphism...")
    # GM(G2, G1) checks if G1 is a subgraph of G2
    GM = isomorphism.GraphMatcher(G2, G1)
    
    is_subgraph = GM.subgraph_is_isomorphic()
    print(f"Is Fiber 1 a (non-induced) subgraph of Fiber 2? {is_subgraph}")
    
    if not is_subgraph:
        print("-> Since it's not even a subgraph, it cannot be an induced subgraph.")
        print("-> Answer: NO.")
    else:
        print("-> It IS a subgraph. Now checking if it can be an INDUCED subgraph...")
        
        count = 0
        found_induced = False
        
        # Get list of nodes for G1 to iterate over
        nodes_g1 = list(G1.nodes())
        
        for mapping in GM.subgraph_isomorphisms_iter():
            count += 1
            
            # Mapping is dict: Node in G2 -> Node in G1 (Wait, let's verify direction)
            # NetworkX docs: mapping maps nodes of G2 (graph) to G1 (subgraph)? 
            # Actually, GraphMatcher(G1, G2) maps G1 to G2.
            # Here we did GraphMatcher(G2, G1).
            # So mapping is from G2 nodes to G1 nodes.
            # But we want to check if the subgraph in G2 induced by the pre-image of G1 is isomorphic.
            
            # Let's reverse the mapping for easier checking: G1 -> G2
            # mapping is {node_in_G2: node_in_G1}
            map_g1_to_g2 = {v: k for k, v in mapping.items()}
            
            is_induced_mapping = True
            for i in range(len(nodes_g1)):
                for j in range(i + 1, len(nodes_g1)):
                    u, v = nodes_g1[i], nodes_g1[j]
                    
                    # Corresponding nodes in G2
                    if u not in map_g1_to_g2 or v not in map_g1_to_g2:
                        # Should not happen if isomorphism is valid
                        continue
                        
                    u_mapped, v_mapped = map_g1_to_g2[u], map_g1_to_g2[v]
                    
                    has_edge_g1 = G1.has_edge(u, v)
                    has_edge_g2 = G2.has_edge(u_mapped, v_mapped)
                    
                    # Induced condition: Edge in G2 <==> Edge in G1
                    # Subgraph iso guarantees: Edge in G1 ==> Edge in G2
                    # So we only need to check: Edge in G2 ==> Edge in G1
                    # i.e., if NO edge in G1, there MUST NOT be an edge in G2
                    
                    if not has_edge_g1 and has_edge_g2:
                        is_induced_mapping = False
                        break
                if not is_induced_mapping:
                    break
            
            if is_induced_mapping:
                print(f"FOUND INDUCED SUBGRAPH! Mapping found after checking {count} mappings.")
                found_induced = True
                break
            
            if count > 5000:
                print("Checked 5000 mappings, stopping search (heuristic).")
                break
        
        if found_induced:
            print("\nANSWER: YES")
            print("You CAN remove 10 nodes from Fiber 2 to get exactly Fiber 1.")
        else:
            print("\nANSWER: Likely NO (or hard to find)")
            print("Fiber 1 is a subgraph, but we couldn't find an induced embedding quickly.")

if __name__ == "__main__":
    main()
