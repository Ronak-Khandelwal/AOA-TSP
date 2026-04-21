"""
TSP Solver algorithms: exact (Held–Karp) and heuristics (NN, 2-Opt)
"""
from typing import List, Tuple
import itertools

# Held–Karp (Dynamic Programming) Exact TSP solver
def held_karp_tsp(cost_matrix: List[List[float]]) -> Tuple[float, list]:
    """
    Returns (min_cost, tour) for given cost matrix; for small N only (N <= 20 feasible).
    cost_matrix: matrix[i][j]=cost from i to j
    tour: list of node indices (route round-trip)
    """
    n = len(cost_matrix)
    C = {}
    for k in range(1, n):
        C[(1 << k, k)] = (cost_matrix[0][k], [0, k])
    for subset_size in range(2, n):
        for subset in itertools.combinations(range(1, n), subset_size):
            bits = 0
            for bit in subset:
                bits |= 1 << bit
            for k in subset:
                prev = bits & ~(1 << k)
                res = []
                for m in subset:
                    if m == 0 or m == k:
                        continue
                    cost = C[(prev, m)][0] + cost_matrix[m][k]
                    res.append((cost, C[(prev, m)][1] + [k]))
                C[(bits, k)] = min(res)
    bits = (2**n - 1) - 1
    res = []
    for k in range(1, n):
        cost = C[(bits, k)][0] + cost_matrix[k][0]
        path = C[(bits, k)][1] + [0]
        res.append((cost, path))
    return min(res)

# Nearest Neighbor + 2-Opt heuristic

def nn_2opt_tsp(cost_matrix: List[List[float]]) -> Tuple[float, list]:
    """
    Returns (approx_cost, tour) of TSP using Nearest Neighbor + 2-Opt improvement
    tour: list of node indices (route is round-trip)
    """
    n = len(cost_matrix)
    # Nearest Neighbor
    unvisited = set(range(n))
    tour = [0]
    unvisited.remove(0)
    while unvisited:
        last = tour[-1]
        next_city = min(unvisited, key=lambda k: cost_matrix[last][k])
        tour.append(next_city)
        unvisited.remove(next_city)
    tour.append(0)

    # 2-Opt
    def tour_length(tour):
        return sum(cost_matrix[tour[i]][tour[i+1]] for i in range(len(tour)-1))

    improved = True
    while improved:
        improved = False
        for i in range(1, n-1):
            for j in range(i+1, n):
                if j - i == 1: continue
                new_tour = tour[:i] + tour[i:j][::-1] + tour[j:]
                if tour_length(new_tour) < tour_length(tour):
                    tour = new_tour
                    improved = True
    return tour_length(tour), tour
