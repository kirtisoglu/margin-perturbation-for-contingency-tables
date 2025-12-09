import numpy as np

def enumerate_fiber(T):
    """
    Enumerate all feasible tables with given margins and fixed entries.
    Uses the same row-restricted DP logic as T.count_tables().
    Returns a list of numpy arrays.
    """

    row_rem = list(T.row_sums)
    col_rem = list(T.col_sums)

    # subtract fixed entries
    for (i, j), v in T.fixed.items():
        row_rem[i] -= v
        col_rem[j] -= v

    all_tables = []

    def backtrack(i, mat, col_left):
        if i == T.n_rows:
            # full table
            if np.all(col_left == 0):
                all_tables.append(mat.copy())
            return

        # fixed entries in row i
        fixed_row = {j: T.fixed[(i, j)] for (ii, j) in T.fixed if ii == i}
        unknown_cols = [j for j in range(T.n_cols) if j not in fixed_row]

        remaining = row_rem[i] - sum(fixed_row.values())
        if remaining < 0:
            return

        # generate possible row allocations (same as your DP)
        for free_row in T._row_vectors(unknown_cols, col_left, remaining):
            full_row = T._fill_vector(free_row, fixed_row)

            # must respect column remaining capacities
            if np.any(full_row > col_left):
                continue

            new_col_left = col_left - full_row
            mat[i] = full_row
            backtrack(i + 1, mat, new_col_left)

    mat = np.zeros((T.n_rows, T.n_cols), dtype=int)
    backtrack(0, mat, np.array(col_rem))

    return all_tables


def get_markov_moves(n_rows, n_cols):
    """
    Generate the basic Markov basis moves for an n_rows x n_cols table.
    Moves are of the form (+1 at i,j; +1 at k,l; -1 at i,l; -1 at k,j).
    """
    moves = []
    for r1 in range(n_rows):
        for r2 in range(r1 + 1, n_rows):
            for c1 in range(n_cols):
                for c2 in range(c1 + 1, n_cols):
                    # Create the move matrix
                    m = np.zeros((n_rows, n_cols), dtype=int)
                    m[r1, c1] = 1
                    m[r2, c2] = 1
                    m[r1, c2] = -1
                    m[r2, c1] = -1
                    moves.append(m)
                    # We only need one sign per pair because the loop in compute_edges
                    # checks A + mv. If we want bidirectional edges, we usually check both.
                    # But wait, compute_edges iterates all A. If A -> B is a move, B -> A is -move.
                    # So if we only include +move, we might miss B->A if we only check A+mv.
                    # Actually, if we iterate all A, we will eventually find B and check B + (-mv)?
                    # No, if we only have +mv in the list, B + (-mv) won't be checked.
                    # So we should include -m as well?
                    # Let's check the original MOVES_3x3.
                    # It had 9 moves. 3x3 has binom(3,2)*binom(3,2) = 3*3 = 9 pairs.
                    # So it only had ONE sign per pair.
                    # Why? Because if A and B are connected, A+mv=B. Then B-mv=A.
                    # If we only check A+mv, we find (A,B).
                    # When we process B, we check B+mv. That's not A.
                    # So we find the edge (A,B) once.
                    # BUT, if the graph is directed or we want to be sure, maybe we need both?
                    # The original code did: edges.append((k, kb)).
                    # If we want undirected edges, finding (A,B) is enough.
                    # However, to be safe and consistent with "neighbors", let's stick to the original pattern:
                    # The original pattern had 9 moves.
                    # Let's assume the original code relied on finding the edge in one direction.
                    pass
    return moves

def table_key(A):
    return tuple(A.flatten())

def compute_edges(fiber):
    if not fiber:
        return []
    
    # Determine shape from first table
    n_rows, n_cols = fiber[0].shape
    moves = get_markov_moves(n_rows, n_cols)
    
    S = {table_key(A) for A in fiber}
    edges = []

    for A in fiber:
        k = table_key(A)
        for mv in moves:
            # Check + move
            B = A + mv
            if np.all(B >= 0):
                kb = table_key(B)
                if kb in S:
                    edges.append((k, kb))
            
            # Check - move (to ensure we find all neighbors if we treat moves as directed steps)
            # The original code ONLY had positive moves.
            # But wait, [1, -1; -1, 1] is a move. [-1, 1; 1, -1] is also a move.
            # The original MOVES_3x3 only listed one of them?
            # Let's check line 55: [[+1, -1, 0], [-1, +1, 0]...]
            # This is +1 at (0,0), (1,1) and -1 at (0,1), (1,0).
            # It did NOT list the negation.
            # So let's stick to that.
            
    return edges


from pyvis.network import Network

def plot_fiber_pyvis(T, output_html="fiber.html"):
    fiber = enumerate_fiber(T)
    edges = compute_edges(fiber)

    keys = [table_key(A) for A in fiber]
    idx = {k: i for i, k in enumerate(keys)}

    net = Network(height="800px", width="100%", bgcolor="#1e1e1e", font_color="white", notebook=False)
    net.set_options("""
    {
      "physics": {
        "barnesHut": {
          "gravitationalConstant": -8000,
          "springLength": 150,
          "springConstant": 0.04
        }
      }
    }
    """)

    # nodes
    for A in fiber:
        k = table_key(A)
        j = idx[k]
        label = str(A)
        net.add_node(j, label=label, title=label, shape="dot", size=20)

    # edges
    for k1, k2 in edges:
        net.add_edge(idx[k1], idx[k2])

    net.write_html(output_html)
    print("Saved:", output_html)
