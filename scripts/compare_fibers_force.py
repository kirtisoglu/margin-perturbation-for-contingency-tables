"""
Compare fibers of 3x3 contingency tables in 3D using Force-Directed Layout (Fruchterman-Reingold)
"""
import numpy as np
from table import Table
from plot_3d import plot_fibers_comparison_3d

def main():
    # Configuration 1: All margins = 3
    print("=" * 60)
    print("Configuration 1: 3x3 table with all margins = 3")
    print("=" * 60)
    T1 = Table(
        n_rows=3,
        n_cols=3,
        row_sums=[3, 3, 3],
        col_sums=[3, 3, 3]
    )
    count1 = T1.count_tables()
    print(f"Number of tables in fiber: {count1}")
    
    # Configuration 2: First row/col = 4, others = 3
    print("=" * 60)
    print("Configuration 2: 3x3 table with first margin = 4, others = 3")
    print("=" * 60)
    T2 = Table(
        n_rows=3,
        n_cols=3,
        row_sums=[4, 3, 3],
        col_sums=[4, 3, 3]
    )
    count2 = T2.count_tables()
    print(f"Number of tables in fiber: {count2}")
    
    print("\n")
    
    # Generate side-by-side 3D comparison using Force-Directed Layout
    print("=" * 60)
    print("Generating 3D Side-by-Side Comparison (Force-Directed)...")
    print("=" * 60)
    plot_fibers_comparison_3d(
        T1, T2,
        title1=f"All margins = 3 ({count1} tables)",
        title2=f"First margin = 4 ({count2} tables)",
        output_html="fiber_comparison_force.html",
        layout_method='force'
    )
    
    print("\n")
    print("=" * 60)
    print("Visualization Summary:")
    print("=" * 60)
    print(f"3D Side-by-side comparison (Force-Directed): fiber_comparison_force.html")
    print("=" * 60)

if __name__ == "__main__":
    main()
