

import numpy as np
from functools import lru_cache



class Table:
    def __init__(self, n_rows, n_cols, row_sums, col_sums, fixed=None):
        """
        n_rows, n_cols : dimensions of the table
        row_sums       : list/array of row sums
        col_sums       : list/array of column sums
        fixed          : dict {(i,j): value} for fixed known cells
        """
        self.n_rows = n_rows
        self.n_cols = n_cols
        self.row_sums = tuple(row_sums)
        self.col_sums = tuple(col_sums)
        self.fixed = fixed if fixed is not None else {}

        self._validate()

    def _validate(self):
        if len(self.row_sums) != self.n_rows or len(self.col_sums) != self.n_cols:
            raise ValueError("Row/column sums don’t match shape.")
        if sum(self.row_sums) != sum(self.col_sums):
            raise ValueError("Row and column sums must match.")
        for (i, j), v in self.fixed.items():
            if i >= self.n_rows or j >= self.n_cols:
                raise ValueError("Fixed entry out of range.")
            if v < 0:
                raise ValueError("Entries must be ≥ 0.")

    # ----------------------------------------------------------
    # COUNT NUMBER OF CONSISTENT TABLES (DP enumeration)
    # ----------------------------------------------------------
    def count_tables(self):
        """
        Returns the number of non-negative integer tables with given
        row sums, column sums, and fixed cell entries.
        Classic DP: row-by-row allocation of column sums.
        """

        # Adjust margins using fixed entries
        row_rem = list(self.row_sums)
        col_rem = list(self.col_sums)

        for (i, j), v in self.fixed.items():
            row_rem[i] -= v
            col_rem[j] -= v

        row_rem = tuple(row_rem)
        col_rem = tuple(col_rem)

        @lru_cache(None)
        def dp(i, col_sums_left):
            """
            Number of ways to fill rows i..end given remaining column sums.
            col_sums_left is a tuple.
            """
            col_sums_left = np.array(col_sums_left)

            if i == self.n_rows:  
                # valid iff all columns are satisfied
                return 1 if np.all(col_sums_left == 0) else 0

            # Vector for row i must sum to row_rem[i]
            rsum = row_rem[i]

            # If this row has fixed cells, subtract them
            fixed_row = {j: self.fixed[(i, j)] for (i2, j) in self.fixed if i2 == i} if self.fixed else {}

            # Unknown columns for this row
            unknown_cols = [j for j in range(self.n_cols) if j not in fixed_row]

            # Remaining sum to assign after fixed contributions
            remaining_sum = rsum - sum(fixed_row.values())

            if remaining_sum < 0:
                return 0

            # Generate all allocations for this row using bounded compositions
            return sum(
                dp(i+1, tuple(col_sums_left - self._fill_vector(vec, fixed_row)))
                for vec in self._row_vectors(unknown_cols, col_sums_left, remaining_sum)
            )

        return dp(0, tuple(col_rem))

    # ----------------------------------------------------------
    # Helper: yield all row allocations respecting column caps
    # ----------------------------------------------------------
    def _row_vectors(self, cols, col_sums_left, target):
        """
        Generate all non-negative integer vectors for columns 'cols'
        whose sum is target and each entry <= remaining column capacity.
        """
        if not cols:
            if target == 0:
                yield np.array([], dtype=int)
            return

        j0 = cols[0]
        maxv = min(target, col_sums_left[j0])

        for v in range(maxv + 1):
            for rest in self._row_vectors(cols[1:], col_sums_left, target - v):
                yield np.concatenate(([v], rest))

    # ----------------------------------------------------------
    # Combine fixed and free partial row vectors
    # ----------------------------------------------------------
    def _fill_vector(self, free_vec, fixed_dict):
        """
        Merge free vector (in order of unknown cols) + fixed dict into full row vector.
        """
        full = np.zeros(self.n_cols, dtype=int)

        # Put fixed
        for j, v in fixed_dict.items():
            full[j] = v

        # Fill unknowns
        free_idx = 0
        for j in range(self.n_cols):
            if j not in fixed_dict:
                full[j] = free_vec[free_idx]
                free_idx += 1

        return full
