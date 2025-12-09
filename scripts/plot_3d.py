"""
3D Graph visualization for contingency table fibers
"""
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.spatial.distance import pdist, squareform
from scipy.stats import chisquare
from sklearn.decomposition import PCA
from sklearn.manifold import Isomap
from plot import table_key, compute_edges, enumerate_fiber


def force_directed_layout_3d(nodes, edges, iterations=1000, dim=3):
    """
    Fruchterman-Reingold force-directed layout algorithm in 3D
    
    Physics simulation:
    - Repulsive forces between all node pairs (like charged particles)
    - Attractive forces along edges (like springs)
    - Simulated annealing (cooling schedule) to converge
    
    Args:
        nodes: list of node indices
        edges: list of (node1, node2) tuples
        iterations: number of iterations for the layout algorithm (increased for better spacing)
        dim: dimensions (3 for 3D)
    
    Returns:
        positions: dict mapping node index to (x, y, z) coordinates
    """
    n = len(nodes)
    
    # Initialize random positions with larger spread
    np.random.seed(42)
    pos = np.random.randn(n, dim) * 20
    
    # Build adjacency info
    adj = {i: set() for i in range(n)}
    for i, j in edges:
        if i < n and j < n:
            adj[i].add(j)
            adj[j].add(i)
    
    # Improved force-directed parameters for better spacing
    k = np.sqrt(1.0 / n) * 80  # Increased optimal distance
    temp = 20.0  # Higher initial temperature
    dt = temp / (iterations + 1)
    
    for iteration in range(iterations):
        # Calculate repulsive forces between all pairs
        disp = np.zeros((n, dim))
        
        for i in range(n):
            for j in range(i + 1, n):
                delta = pos[i] - pos[j]
                dist = np.linalg.norm(delta)
                if dist > 0:
                    # Stronger repulsive force to prevent overlap
                    force = (k * k / dist) * 1.5
                    delta_normalized = delta / dist
                    disp[i] += delta_normalized * force
                    disp[j] -= delta_normalized * force
        
        # Calculate attractive forces for edges
        for i, j in edges:
            if i < n and j < n:
                delta = pos[i] - pos[j]
                dist = np.linalg.norm(delta)
                if dist > 0:
                    # Attractive force (spring-like)
                    force = dist * dist / k
                    delta_normalized = delta / dist
                    disp[i] -= delta_normalized * force
                    disp[j] += delta_normalized * force
        
        # Update positions with cooling
        for i in range(n):
            disp_norm = np.linalg.norm(disp[i])
            if disp_norm > 0:
                pos[i] += (disp[i] / disp_norm) * min(disp_norm, temp)
        
        temp -= dt
    
    return {i: pos[i] for i in range(n)}


import umap
import warnings

# Suppress UMAP warnings about n_neighbors being large relative to dataset size
warnings.filterwarnings('ignore', category=UserWarning, module='umap')

def umap_layout_3d(tables, n_neighbors=15, min_dist=0.1, random_state=42):
    """
    Compute 3D layout using UMAP embedding
    
    Args:
        tables: list of numpy arrays (contingency tables)
        n_neighbors: UMAP parameter
        min_dist: UMAP parameter
        random_state: Seed for reproducibility
        
    Returns:
        positions: dict mapping node index to (x, y, z) coordinates
    """
    # Flatten tables to vectors for embedding
    data = np.array([t.flatten() for t in tables])
    
    # Adjust n_neighbors if dataset is small
    n_samples = len(data)
    effective_n_neighbors = min(n_neighbors, n_samples - 1)
    
    reducer = umap.UMAP(
        n_components=3,
        n_neighbors=effective_n_neighbors,
        min_dist=min_dist,
        random_state=random_state,
        n_jobs=1  # Avoid parallelism issues in some environments
    )
    
    embedding = reducer.fit_transform(data)
    
    return {i: embedding[i] for i in range(n_samples)}


def isomap_layout_3d(tables, n_neighbors=5):
    """
    Compute 3D layout using Isomap embedding.
    Isomap preserves geodesic distances, approximating graph isomorphism.
    
    Args:
        tables: list of numpy arrays (contingency tables)
        n_neighbors: Number of neighbors for Isomap (should be small for grid-like graphs)
        
    Returns:
        positions: dict mapping node index to (x, y, z) coordinates
    """
    # Flatten tables to vectors
    data = np.array([t.flatten() for t in tables])
    n_samples = len(data)
    
    # Use Isomap
    iso = Isomap(n_components=3, n_neighbors=n_neighbors)
    embedding = iso.fit_transform(data)
    
    return {i: embedding[i] for i in range(n_samples)}


def compute_joint_pca_layout(fiber1, fiber2):
    """
    Compute 3D layout using Joint PCA on both fibers.
    
    Args:
        fiber1: list of numpy arrays (tables from fiber 1)
        fiber2: list of numpy arrays (tables from fiber 2)
        
    Returns:
        pos1: dict mapping index to (x,y,z) for fiber 1
        pos2: dict mapping index to (x,y,z) for fiber 2
    """
    # Flatten tables
    data1 = np.array([t.flatten() for t in fiber1])
    data2 = np.array([t.flatten() for t in fiber2])
    
    # Combine data for joint PCA
    combined_data = np.vstack([data1, data2])
    
    # Fit PCA
    pca = PCA(n_components=3)
    transformed_combined = pca.fit_transform(combined_data)
    
    # Split back
    n1 = len(fiber1)
    transformed1 = transformed_combined[:n1]
    transformed2 = transformed_combined[n1:]
    
    pos1 = {i: transformed1[i] for i in range(n1)}
    pos2 = {i: transformed2[i] for i in range(len(fiber2))}
    
    return pos1, pos2


def compute_table_stats(tables):
    """
    Compute statistics for each table for coloring.
    
    Args:
        tables: list of numpy arrays
        
    Returns:
        dict of stats: {'n11': [...], 'chisq': [...]}
    """
    n11_vals = [t[0, 0] for t in tables]
    
    chisq_vals = []
    for t in tables:
        # Compute expected values under independence
        row_sums = t.sum(axis=1)
        col_sums = t.sum(axis=0)
        total = t.sum()
        expected = np.outer(row_sums, col_sums) / total
        
        # Chi-square statistic
        # Avoid division by zero if expected is 0 (shouldn't happen for valid tables > 0 margins)
        with np.errstate(divide='ignore', invalid='ignore'):
            chi2 = np.sum((t - expected)**2 / expected)
            chisq_vals.append(chi2)
            
    return {'n11': n11_vals, 'chisq': chisq_vals}


def create_3d_fiber_plot(T, title="Fiber Graph", color='#0066CC', layout_method='force', positions=None, color_by=None):
    """
    Create a 3D plotly visualization of the fiber graph
    
    Args:
        T: Table object
        title: Title for the plot
        color: Default color for nodes and edges
        layout_method: 'force', 'umap', 'pca', or 'isomap' (ignored if positions is provided)
        positions: Optional dict mapping node index to (x, y, z). If provided, layout_method is ignored.
        color_by: 'n11' or 'chisq' to color nodes by property
        
    Returns:
        Plotly figure data (traces)
    """
    fiber = enumerate_fiber(T)
    edges = compute_edges(fiber)
    
    keys = [table_key(A) for A in fiber]
    idx = {k: i for i, k in enumerate(keys)}
    
    # Convert edges to node indices
    edge_indices = [(idx[k1], idx[k2]) for k1, k2 in edges if k1 in idx and k2 in idx]
    
    # Compute 3D layout if not provided
    n = len(fiber)
    
    if positions is None:
        if layout_method == 'umap':
            positions = umap_layout_3d(fiber)
        elif layout_method == 'isomap':
            positions = isomap_layout_3d(fiber)
        elif layout_method == 'pca':
            # For single fiber PCA
            data = np.array([t.flatten() for t in fiber])
            pca = PCA(n_components=3)
            transformed = pca.fit_transform(data)
            positions = {i: transformed[i] for i in range(n)}
        else:
            positions = force_directed_layout_3d(list(range(n)), edge_indices)
    
    # Extract coordinates
    x_nodes = [positions[i][0] for i in range(n)]
    y_nodes = [positions[i][1] for i in range(n)]
    z_nodes = [positions[i][2] for i in range(n)]
    
    # Create edge traces with much better visibility
    x_edges = []
    y_edges = []
    z_edges = []
    
    for i, j in edge_indices:
        x_edges.extend([positions[i][0], positions[j][0], None])
        y_edges.extend([positions[i][1], positions[j][1], None])
        z_edges.extend([positions[i][2], positions[j][2], None])
    
    # Edge trace - much more visible
    edge_trace = go.Scatter3d(
        x=x_edges, y=y_edges, z=z_edges,
        mode='lines',
        line=dict(color='#888888', width=2),  # Grey edges for colored plots
        hoverinfo='none',
        name='Edges',
        showlegend=False,
        opacity=0.4
    )
    
    # Compute stats for coloring
    stats = compute_table_stats(fiber)
    
    marker_dict = dict(
        size=8,
        line=dict(color='black', width=1)
    )
    
    if color_by == 'n11':
        marker_dict['color'] = stats['n11']
        marker_dict['colorscale'] = 'Viridis'
        marker_dict['colorbar'] = dict(title='n11')
        marker_dict['showscale'] = True
    elif color_by == 'chisq':
        marker_dict['color'] = stats['chisq']
        marker_dict['colorscale'] = 'Plasma'
        marker_dict['colorbar'] = dict(title='Chi-sq')
        marker_dict['showscale'] = True
    else:
        marker_dict['color'] = color
    
    # Create hover text with table representations
    hover_text = []
    for i, A in enumerate(fiber):
        table_str = '<br>'.join([' '.join(map(str, row)) for row in A])
        extra_info = ""
        if color_by:
            val = stats[color_by][i]
            extra_info = f"<br><b>{color_by}:</b> {val:.2f}"
            
        hover_text.append(f'<b>Table:</b><br>{table_str}{extra_info}')
    
    # Node trace
    node_trace = go.Scatter3d(
        x=x_nodes, y=y_nodes, z=z_nodes,
        mode='markers',
        marker=marker_dict,
        text=hover_text,
        hoverinfo='text',
        name=title,
        showlegend=True
    )
    
    return [edge_trace, node_trace]


def plot_fibers_comparison_3d(T1, T2, title1="Fiber 1", title2="Fiber 2", 
                               output_html="fiber_comparison_3d.html",
                               layout_method='force',
                               color_by=None):
    """
    Create side-by-side 3D comparison of two fibers
    
    Args:
        T1: First Table object
        T2: Second Table object
        title1: Title for first fiber
        title2: Title for second fiber
        output_html: Output HTML filename
        layout_method: 'force', 'umap', 'pca', or 'isomap'
        color_by: 'n11' or 'chisq'
    """
    # Create subplot figure
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=(title1, title2),
        specs=[[{'type': 'scatter3d'}, {'type': 'scatter3d'}]],
        horizontal_spacing=0.05
    )
    
    pos1 = None
    pos2 = None
    
    if layout_method == 'pca':
        # Compute joint PCA
        fiber1 = enumerate_fiber(T1)
        fiber2 = enumerate_fiber(T2)
        pos1, pos2 = compute_joint_pca_layout(fiber1, fiber2)
    
    # Generate plots for both fibers
    # Note: For side-by-side with colorbars, plotly can be tricky.
    # We'll let the first trace control the colorbar if needed.
    
    traces1 = create_3d_fiber_plot(T1, title1, color='#FF1493', layout_method=layout_method, positions=pos1, color_by=color_by)
    traces2 = create_3d_fiber_plot(T2, title2, color='#1E90FF', layout_method=layout_method, positions=pos2, color_by=color_by)
    
    # Add traces to subplots
    for trace in traces1:
        fig.add_trace(trace, row=1, col=1)
    
    for trace in traces2:
        # Disable colorbar for second plot to avoid duplication if using same scale
        if color_by and hasattr(trace, 'marker') and isinstance(trace.marker, dict):
             trace.marker['showscale'] = False
        fig.add_trace(trace, row=1, col=2)
    
    if layout_method == 'umap':
        layout_name = "UMAP Embedding"
    elif layout_method == 'pca':
        layout_name = "Joint PCA Projection"
    elif layout_method == 'isomap':
        layout_name = "Isomap Embedding"
    else:
        layout_name = "Fruchterman-Reingold Layout"
        
    title_text = f"3D Fiber Comparison ({layout_name})"
    if color_by:
        title_text += f" - Colored by {color_by}"
    
    # Update layout - white background with visible axes
    fig.update_layout(
        title={
            'text': title_text,
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 24, 'color': 'black'}
        },
        showlegend=True,
        hovermode='closest',
        height=800,
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(color='black')
    )
    
    # Update 3D scene properties for both subplots - visible axes with grid
    for i in [1, 2]:
        fig.update_scenes(
            dict(
                xaxis=dict(
                    showgrid=True, 
                    gridwidth=1, 
                    gridcolor='lightgray',
                    showbackground=True, 
                    backgroundcolor='white',
                    zeroline=True,
                    visible=True,
                    title='X'
                ),
                yaxis=dict(
                    showgrid=True, 
                    gridwidth=1, 
                    gridcolor='lightgray',
                    showbackground=True, 
                    backgroundcolor='white',
                    zeroline=True,
                    visible=True,
                    title='Y'
                ),
                zaxis=dict(
                    showgrid=True, 
                    gridwidth=1, 
                    gridcolor='lightgray',
                    showbackground=True, 
                    backgroundcolor='white',
                    zeroline=True,
                    visible=True,
                    title='Z'
                ),
                bgcolor='white'
            ),
            row=1, col=i
        )
    
    # Save to HTML
    fig.write_html(output_html)
    print(f"Saved 3D comparison to: {output_html}")
    
    return fig


def plot_single_fiber_3d(T, title="Fiber Graph", output_html="fiber_3d.html", layout_method='force'):
    """
    Create a single 3D fiber visualization
    
    Args:
        T: Table object
        title: Title for the plot
        output_html: Output HTML filename
        layout_method: 'force', 'umap', 'pca', or 'isomap'
    """
    traces = create_3d_fiber_plot(T, title, color='#9932CC', layout_method=layout_method)  # Dark Orchid
    
    fig = go.Figure(data=traces)
    
    fig.update_layout(
        title={
            'text': title,
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 24, 'color': 'black'}
        },
        showlegend=True,
        hovermode='closest',
        height=800,
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(color='black'),
        scene=dict(
            xaxis=dict(
                showgrid=True, 
                gridwidth=1, 
                gridcolor='lightgray',
                showbackground=True, 
                backgroundcolor='white',
                zeroline=True,
                visible=True,
                title='X'
            ),
            yaxis=dict(
                showgrid=True, 
                gridwidth=1, 
                gridcolor='lightgray',
                showbackground=True, 
                backgroundcolor='white',
                zeroline=True,
                visible=True,
                title='Y'
            ),
            zaxis=dict(
                showgrid=True, 
                gridwidth=1, 
                gridcolor='lightgray',
                showbackground=True, 
                backgroundcolor='white',
                zeroline=True,
                visible=True,
                title='Z'
            ),
            bgcolor='white'
        )
    )
    
    fig.write_html(output_html)
    print(f"Saved 3D visualization to: {output_html}")
    
    return fig
