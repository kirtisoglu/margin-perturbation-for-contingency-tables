"""
Compute and print degree sequences for the two fibers
"""
import numpy as np
from table import Table
from analyze_structure import analyze_fiber_structure

def main():
    # Configuration 1: All margins = 3
    T1 = Table(
        n_rows=3,
        n_cols=3,
        row_sums=[3, 3, 3],
        col_sums=[3, 3, 3]
    )
    props1, G1, _ = analyze_fiber_structure(T1, "Fiber 1")
    degrees1 = sorted([d for n, d in G1.degree()])
    
    # Configuration 2: First row/col = 4, others = 3
    T2 = Table(
        n_rows=3,
        n_cols=3,
        row_sums=[4, 3, 3],
        col_sums=[4, 3, 3]
    )
    props2, G2, _ = analyze_fiber_structure(T2, "Fiber 2")
    degrees2 = sorted([d for n, d in G2.degree()])
    
    print("=" * 60)
    print("DEGREE SEQUENCES")
    print("=" * 60)
    
    print(f"\nFiber 1 (Margins 3,3,3) - {len(degrees1)} nodes:")
    print(f"Min: {min(degrees1)}, Max: {max(degrees1)}, Avg: {np.mean(degrees1):.2f}")
    print("-" * 40)
    print(degrees1)
    
    print(f"\nFiber 2 (Margins 4,3,3 | 4,3,3) - {len(degrees2)} nodes:")
    print(f"Min: {min(degrees2)}, Max: {max(degrees2)}, Avg: {np.mean(degrees2):.2f}")
    print("-" * 40)
    print(degrees2)
    print("=" * 60)

if __name__ == "__main__":
    main()
