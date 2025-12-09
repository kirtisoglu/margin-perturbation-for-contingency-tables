"""
Generate interactive PyVis visualizations for 3x3 contingency table fibers
"""
from table import Table
from plot import plot_fiber_pyvis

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
    
    output1 = "fiber_333_pyvis.html"
    print(f"Generating interactive visualization: {output1}")
    plot_fiber_pyvis(T1, output_html=output1)
    
    print("\n")
    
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
    
    output2 = "fiber_433_pyvis.html"
    print(f"Generating interactive visualization: {output2}")
    plot_fiber_pyvis(T2, output_html=output2)
    
    print("\n")
    print("=" * 60)
    print("Visualization Summary:")
    print("=" * 60)
    print(f"1. Fiber 1 (3,3,3): {output1}")
    print(f"2. Fiber 2 (4,3,3): {output2}")
    print("=" * 60)

if __name__ == "__main__":
    main()
