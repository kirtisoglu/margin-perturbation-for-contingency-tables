"""
Compare fibers of 3x3 contingency tables with different margin configurations in 3D
"""
import numpy as np
from table import Table
from plot import plot_fiber_pyvis
from plot_3d import plot_fibers_comparison_3d, plot_single_fiber_3d

def main():
    # Configuration 1: All margins = 3
    print("=" * 60)
    print("Configuration 1: 3x3 table with all margins = 3")
    print("Row sums: [3, 3, 3], Column sums: [3, 3, 3]")
    print("=" * 60)
    
    T1 = Table(
        n_rows=3,
        n_cols=3,
        row_sums=[3, 3, 3],
        col_sums=[3, 3, 3]
    )
    
    count1 = T1.count_tables()
    print(f"Number of tables in fiber: {count1}")
    
    # Generate 2D visualization
    print("Generating 2D visualization...")
    plot_fiber_pyvis(T1, output_html="fiber_333.html")
    
    # Generate 3D visualization
    print("Generating 3D visualization (UMAP)...")
    plot_single_fiber_3d(T1, 
                         title="Fiber: All margins = 3 (55 tables)", 
                         output_html="fiber_333_3d.html",
                         layout_method='umap')
    
    print("\n")
    
    # Configuration 2: First row/col = 4, others = 3
    print("=" * 60)
    print("Configuration 2: 3x3 table with first margin = 4, others = 3")
    print("Row sums: [4, 3, 3], Column sums: [4, 3, 3]")
    print("=" * 60)
    
    T2 = Table(
        n_rows=3,
        n_cols=3,
        row_sums=[4, 3, 3],
        col_sums=[4, 3, 3]
    )
    
    count2 = T2.count_tables()
    print(f"Number of tables in fiber: {count2}")
    
    # Generate 2D visualization
    print("Generating 2D visualization...")
    plot_fiber_pyvis(T2, output_html="fiber_433.html")
    
    # Generate 3D visualization
    print("Generating 3D visualization (UMAP)...")
    plot_single_fiber_3d(T2, 
                         title="Fiber: First margin = 4, others = 3 (65 tables)", 
                         output_html="fiber_433_3d.html",
                         layout_method='umap')
    
    print("\n")
    
    # Generate side-by-side 3D comparison
    print("=" * 60)
    print("Generating 3D Side-by-Side Comparison (UMAP)...")
    print("=" * 60)
    plot_fibers_comparison_3d(
        T1, T2,
        title1=f"All margins = 3 ({count1} tables)",
        title2=f"First margin = 4 ({count2} tables)",
        output_html="fiber_comparison_3d.html",
        layout_method='umap'
    )
    
    print("\n")
    print("=" * 60)
    print("Visualization Summary:")
    print("=" * 60)
    print(f"Fiber 1 (all margins = 3): {count1} tables")
    print(f"  - 2D visualization: fiber_333.html")
    print(f"  - 3D visualization: fiber_333_3d.html")
    print()
    print(f"Fiber 2 (first margin = 4, others = 3): {count2} tables")
    print(f"  - 2D visualization: fiber_433.html")
    print(f"  - 3D visualization: fiber_433_3d.html")
    print()
    print(f"3D Side-by-side comparison: fiber_comparison_3d.html")
    print("=" * 60)

if __name__ == "__main__":
    main()
