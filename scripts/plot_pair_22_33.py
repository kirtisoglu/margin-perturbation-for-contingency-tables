"""
Generate a 3-panel visualization of the subgraph structure for Fiber(2,2) vs Fiber(3,3):
1. The 1-node induced subgraph (Extra nodes)
2. The full 4-node graph (Fiber 2) colored by group (Red=Extra, Blue=Core)
3. The 3-node induced subgraph (Core nodes, isomorphic to Fiber 1)
"""
import numpy as np
import networkx as nx
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from networkx.algorithms import isomorphism
from table import Table
from analyze_structure import analyze_fiber_structure
from plot_3d import force_directed_layout_3d

def create_trace(G, nodes, title, color_map=None, default_color='#0066CC'):
    """
    Create Plotly traces for a graph (or subgraph)
    """
    # Create subgraph if nodes is a subset
    if len(nodes) < G.number_of_nodes():
        H = G.subgraph(nodes)
    else:
        H = G
        
    # Re-index nodes for layout (0 to N-1)
    node_list = sorted(list(H.nodes()))
    node_map = {n: i for i, n in enumerate(node_list)}
    
    edges = []
    for u, v in H.edges():
        edges.append((node_map[u], node_map[v]))
        
    # Compute Layout
    if len(node_list) > 0:
        positions = force_directed_layout_3d(list(range(len(node_list))), edges)
    else:
        positions = []
    
    # Extract coordinates
    x_nodes = [positions[i][0] for i in range(len(node_list))]
    y_nodes = [positions[i][1] for i in range(len(node_list))]
    z_nodes = [positions[i][2] for i in range(len(node_list))]
    
    # Edge Trace
    x_edges = []
    y_edges = []
    z_edges = []
    
    for i, j in edges:
        x_edges.extend([positions[i][0], positions[j][0], None])
        y_edges.extend([positions[i][1], positions[j][1], None])
        z_edges.extend([positions[i][2], positions[j][2], None])
        
    edge_trace = go.Scatter3d(
        x=x_edges, y=y_edges, z=z_edges,
        mode='lines',
        line=dict(color='#888888', width=2),
        hoverinfo='none',
        showlegend=False,
        opacity=0.5
    )
    
    # Node Colors
    node_colors = []
    if color_map:
        for n in node_list:
            node_colors.append(color_map.get(n, default_color))
    else:
        node_colors = default_color
        
    # Node Trace
    node_trace = go.Scatter3d(
        x=x_nodes, y=y_nodes, z=z_nodes,
        mode='markers',
        marker=dict(
            size=10,
            color=node_colors,
            line=dict(color='black', width=1)
        ),
        name=title,
        hoverinfo='text',
        text=[f"Node {n}" for n in node_list]
    )
    
    return [edge_trace, node_trace]

def main():
    print("=" * 60)
    print("GENERATING SUBGRAPH ANALYSIS PLOT (2,2 vs 3,3)")
    print("=" * 60)
    
    # 1. Build Graphs
    print("Building Fiber 1 (2x2, margins 2)...")
    T1 = Table(2, 2, [2, 2], [2, 2])
    _, G1, _ = analyze_fiber_structure(T1, "Fiber 1")
    
    print("Building Fiber 2 (2x2, margins 3)...")
    T2 = Table(2, 2, [3, 3], [3, 3])
    _, G2, _ = analyze_fiber_structure(T2, "Fiber 2")
    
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

    # 3. Identify Sets of Nodes
    core_nodes = set(mapping.values())
    all_nodes = set(G2.nodes())
    extra_nodes = all_nodes - core_nodes
    
    print(f"Core Nodes: {len(core_nodes)}")
    print(f"Extra Nodes: {len(extra_nodes)}")
    
    # 4. Create Plots
    fig = make_subplots(
        rows=1, cols=3,
        subplot_titles=("1. Extra Subgraph (1 node)", "2. Full Graph (Colored)", "3. Core Subgraph (3 nodes)"),
        specs=[[{'type': 'scatter3d'}, {'type': 'scatter3d'}, {'type': 'scatter3d'}]],
        horizontal_spacing=0.02
    )
    
    # Panel 1: Extra Subgraph
    traces1 = create_trace(G2, list(extra_nodes), "Extra", default_color='red')
    for t in traces1: fig.add_trace(t, row=1, col=1)
    
    # Panel 2: Full Graph Colored
    # Color map: Extra=Red, Core=Blue
    color_map = {n: 'red' if n in extra_nodes else 'blue' for n in all_nodes}
    traces2 = create_trace(G2, list(all_nodes), "Full", color_map=color_map)
    for t in traces2: fig.add_trace(t, row=1, col=2)
    
    # Panel 3: Core Subgraph
    traces3 = create_trace(G2, list(core_nodes), "Core", default_color='blue')
    for t in traces3: fig.add_trace(t, row=1, col=3)
    
    # Update Layout
    fig.update_layout(
        title={
            'text': "Subgraph Structure Analysis: Fiber(2,2) vs Fiber(3,3)",
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 20}
        },
        showlegend=False,
        height=600,
        plot_bgcolor='white',
        paper_bgcolor='white'
    )
    
    # Update Scenes
    for i in [1, 2, 3]:
        fig.update_scenes(
            dict(
                xaxis=dict(visible=False),
                yaxis=dict(visible=False),
                zaxis=dict(visible=False),
                bgcolor='white'
            ),
            row=1, col=i
        )
        
    output_html = "fiber_22_33_analysis.html"
    fig.write_html(output_html)
    print(f"Saved visualization to: {output_html}")

if __name__ == "__main__":
    main()
