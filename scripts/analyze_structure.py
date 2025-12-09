"""
Analyze structural properties of contingency table fibers
"""
import numpy as np
import networkx as nx
from table import Table
from plot import enumerate_fiber, compute_edges, table_key


def analyze_fiber_structure(T, name="Fiber"):
    """
    Compute structural properties of a fiber graph
    
    Args:
        T: Table object
        name: Name for this fiber
        
    Returns:
        dict of properties
    """
    fiber = enumerate_fiber(T)
    edges = compute_edges(fiber)
    
    # Build NetworkX graph
    keys = [table_key(A) for A in fiber]
    idx_to_key = {i: k for i, k in enumerate(keys)}
    key_to_idx = {k: i for i, k in enumerate(keys)}
    
    G = nx.Graph()
    G.add_nodes_from(range(len(fiber)))
    
    for k1, k2 in edges:
        if k1 in key_to_idx and k2 in key_to_idx:
            G.add_edge(key_to_idx[k1], key_to_idx[k2])
    
    # Compute properties
    props = {
        'name': name,
        'num_nodes': G.number_of_nodes(),
        'num_edges': G.number_of_edges(),
        'is_connected': nx.is_connected(G),
        'num_components': nx.number_connected_components(G),
        'diameter': nx.diameter(G) if nx.is_connected(G) else 'N/A (disconnected)',
        'avg_clustering': nx.average_clustering(G),
        'density': nx.density(G),
    }
    
    # Degree statistics
    degrees = [d for n, d in G.degree()]
    props['min_degree'] = min(degrees)
    props['max_degree'] = max(degrees)
    props['avg_degree'] = np.mean(degrees)
    props['degree_distribution'] = dict(sorted(
        {d: degrees.count(d) for d in set(degrees)}.items()
    ))
    
    return props, G, keys


def compare_fibers(T1, T2):
    """
    Compare two fibers and check for intersection
    
    Args:
        T1: First Table object
        T2: Second Table object
    """
    print("=" * 70)
    print("FIBER STRUCTURE ANALYSIS")
    print("=" * 70)
    print()
    
    # Analyze both fibers
    props1, G1, keys1 = analyze_fiber_structure(T1, "Fiber 1")
    props2, G2, keys2 = analyze_fiber_structure(T2, "Fiber 2")
    
    # Check intersection
    keys1_set = set(keys1)
    keys2_set = set(keys2)
    intersection = keys1_set & keys2_set
    
    print("CONFIGURATION COMPARISON:")
    print("-" * 70)
    print(f"Fiber 1: row sums {list(T1.row_sums)}, col sums {list(T1.col_sums)}")
    print(f"Fiber 2: row sums {list(T2.row_sums)}, col sums {list(T2.col_sums)}")
    print()
    
    print("INTERSECTION ANALYSIS:")
    print("-" * 70)
    print(f"Number of tables in Fiber 1: {len(keys1_set)}")
    print(f"Number of tables in Fiber 2: {len(keys2_set)}")
    print(f"Number of shared tables: {len(intersection)}")
    print()
    
    if len(intersection) == 0:
        print("✓ The fibers are DISJOINT (no common tables)")
        print("  → This is expected: different margin constraints = different tables")
    else:
        print(f"✗ The fibers share {len(intersection)} tables")
        print("\nShared tables:")
        for key in list(intersection)[:5]:  # Show first 5
            arr = np.array(key).reshape(T1.n_rows, T1.n_cols)
            print(f"  {key}")
    
    print()
    print("STRUCTURAL PROPERTIES:")
    print("-" * 70)
    
    # Format properties for display
    for prop_name in ['num_nodes', 'num_edges', 'is_connected', 'num_components', 
                      'diameter', 'avg_clustering', 'density', 
                      'min_degree', 'max_degree', 'avg_degree']:
        val1 = props1[prop_name]
        val2 = props2[prop_name]
        
        if isinstance(val1, float):
            print(f"{prop_name:20s}: {val1:8.4f}  |  {val2:8.4f}")
        else:
            print(f"{prop_name:20s}: {str(val1):8s}  |  {str(val2):8s}")
    
    print()
    print("DEGREE DISTRIBUTION:")
    print("-" * 70)
    print("Degree | Fiber 1 Count | Fiber 2 Count")
    print("-" * 70)
    
    all_degrees = sorted(set(list(props1['degree_distribution'].keys()) + 
                            list(props2['degree_distribution'].keys())))
    
    for deg in all_degrees:
        count1 = props1['degree_distribution'].get(deg, 0)
        count2 = props2['degree_distribution'].get(deg, 0)
        print(f"{deg:6d} | {count1:13d} | {count2:13d}")
    
    print()
    print("=" * 70)
    print("WHY FORCE-DIRECTED LAYOUT?")
    print("=" * 70)
    print("""
Force-directed layout (Fruchterman-Reingold algorithm) was chosen because:

1. **Aesthetic positioning**: Places connected nodes close together
2. **Standard visualization**: Common for abstract graph visualization
3. **3D embedding**: Works well for spatial separation

HOWEVER, force-directed layout has limitations:
- Positions are ARBITRARY (no mathematical meaning to coordinates)
- Different runs give different layouts (random initialization)
- Doesn't preserve graph distances well
- Hard to compare structure across different graphs

BETTER APPROACHES for structural comparison:
1. **Graph metrics** (shown above): Quantitative comparison
2. **Spectral embedding**: Use graph Laplacian eigenvectors (preserves structure)
3. **Graph isomorphism testing**: Check if graphs are structurally identical
4. **Motif analysis**: Count specific subgraph patterns
    """)
    
    print("=" * 70)
    
    return props1, props2, intersection


if __name__ == "__main__":
    # Configuration 1: All margins = 3
    T1 = Table(
        n_rows=3,
        n_cols=3,
        row_sums=[3, 3, 3],
        col_sums=[3, 3, 3]
    )
    
    # Configuration 2: First row/col = 4, others = 3
    T2 = Table(
        n_rows=3,
        n_cols=3,
        row_sums=[4, 3, 3],
        col_sums=[4, 3, 3]
    )
    
    compare_fibers(T1, T2)
