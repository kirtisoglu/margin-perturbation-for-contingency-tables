"""
Compute and compare the Graph Laplacian Spectrum (Eigenvalues)
This provides a 'spectral fingerprint' of the graph structure.
"""
import numpy as np
import networkx as nx
from table import Table
from analyze_structure import analyze_fiber_structure

def get_spectrum(T, name):
    _, G, _ = analyze_fiber_structure(T, name)
    # Compute Normalized Laplacian Spectrum
    # Eigenvalues are in range [0, 2]
    eigenvalues = nx.normalized_laplacian_spectrum(G)
    return sorted(eigenvalues)

def main():
    print("=" * 60)
    print("SPECTRAL ANALYSIS (Graph Laplacian Eigenvalues)")
    print("=" * 60)
    print("Comparing the 'shape' of the graphs using their spectrum.")
    print("Similar spectra = Similar global structure and connectivity.")
    print("-" * 60)

    # Fiber 1
    T1 = Table(3, 3, [3, 3, 3], [3, 3, 3])
    spec1 = get_spectrum(T1, "Fiber 1")
    
    # Fiber 2
    T2 = Table(3, 3, [4, 3, 3], [4, 3, 3])
    spec2 = get_spectrum(T2, "Fiber 2")
    
    print(f"\nFiber 1 (55 nodes): First 10 Eigenvalues:")
    print(np.array(spec1[:10]))
    
    print(f"\nFiber 2 (65 nodes): First 10 Eigenvalues:")
    print(np.array(spec2[:10]))
    
    # Compare
    # We can compare the distribution of eigenvalues (Spectral Density)
    print("\n" + "=" * 60)
    print("Spectral Gap (2nd smallest eigenvalue):")
    print(f"Fiber 1: {spec1[1]:.6f}")
    print(f"Fiber 2: {spec2[1]:.6f}")
    print("-> Determines how 'well-connected' the graph is (Algebraic Connectivity).")
    
    print("\nLargest Eigenvalue:")
    print(f"Fiber 1: {spec1[-1]:.6f}")
    print(f"Fiber 2: {spec2[-1]:.6f}")
    print("=" * 60)

if __name__ == "__main__":
    main()
