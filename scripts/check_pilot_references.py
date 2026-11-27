"""Trusted post-hoc exact checks for six pilot tasks; never executes submitted code."""
import argparse
import itertools
import json
from collections import Counter, deque
from pathlib import Path


def graph(n, edges):
    adjacent = [set() for _ in range(n)]
    for a, b in edges:
        if a == b or not (0 <= a < n and 0 <= b < n) or b in adjacent[a]:
            raise ValueError('Not a simple graph')
        adjacent[a].add(b)
        adjacent[b].add(a)
    return adjacent


def connected(adjacent):
    seen, pending = set(), [0]
    while pending:
        v = pending.pop()
        if v not in seen:
            seen.add(v)
            pending.extend(adjacent[v] - seen)
    return len(seen) == len(adjacent)


def tree_key(adjacent):
    # Leaf peeling finds the center(s); rooted bracket encodings remove label dependence.
    degree = list(map(len, adjacent))
    leaves = [v for v, d in enumerate(degree) if d <= 1]
    remaining = len(adjacent)
    while remaining > 2:
        remaining -= len(leaves)
        new = []
        for v in leaves:
            for w in adjacent[v]:
                degree[w] -= 1
                if degree[w] == 1:
                    new.append(w)
        leaves = new

    def rooted(v, parent):
        return '(' + ''.join(sorted(rooted(w, v) for w in adjacent[v] if w != parent)) + ')'

    return min(rooted(v, -1) for v in leaves)


def odd_trees():
    trees = {'()': [set()]}
    inventory = [1]
    for n in range(2, 11):
        expanded = {}
        # Every tree can be obtained by removing a leaf, so this construction is exhaustive.
        for adjacent in trees.values():
            for v in range(n - 1):
                new = [set(neighbors) for neighbors in adjacent] + [{v}]
                new[v].add(n - 1)
                expanded.setdefault(tree_key(new), new)
        trees = expanded
        inventory.append(len(trees))
    odd = [a for a in trees.values() if all(len(neighbors) % 2 for neighbors in a)]
    witnesses = [[(v, w) for v, neighbors in enumerate(a) for w in sorted(neighbors) if v < w]
                 for a in odd]
    return {'answer': len(odd), 'all_unlabeled_tree_counts_n1_to_n10': inventory,
            'odd_degree_sequences': dict(Counter(str(sorted(map(len, a))) for a in odd)),
            'witness_edges_zero_based': witnesses}


def bipartite_flow(left, right):
    n, m = len(left), len(right)
    source, target = n + m, n + m + 1
    residual = [[0] * (n + m + 2) for _ in range(n + m + 2)]
    for i, capacity in enumerate(left):
        residual[source][i] = capacity
        for j in range(m):
            residual[i][n + j] = 1
    for j, capacity in enumerate(right):
        residual[n + j][target] = capacity
    total = 0
    while True:
        parents = {source: None}
        pending = deque([source])
        while pending and target not in parents:
            v = pending.popleft()
            for w, capacity in enumerate(residual[v]):
                if capacity > 0 and w not in parents:
                    parents[w] = v
                    pending.append(w)
        if target not in parents:
            return total
        v = target
        while parents[v] is not None:
            u = parents[v]
            residual[u][v] -= 1
            residual[v][u] += 1
            v = u
        total += 1


def conference():
    degrees = [6, 6] + [5] * 5 + [3] + [1] * 4
    partitions = set()
    for size in range(1, 7):
        for selected in itertools.combinations(range(12), size):
            left = tuple(sorted(degrees[i] for i in selected))
            if sum(left) != 22:
                continue
            right = tuple(sorted(degrees[i] for i in range(12) if i not in selected))
            partitions.add((left, right))
    feasible = [(l, r) for l, r in partitions if bipartite_flow(l, r) == 22]
    return {'answer': 'inconsistent under cross-faculty simple bipartite interpretation',
            'degree_sum': sum(degrees), 'balanced_distinct_partitions': len(partitions),
            'feasible_partitions': feasible}


def degree_existence():
    # Explicit independently checked construction, with five degree-5 vertices.
    edges = list(itertools.combinations(range(5), 2)) + [(0, 5), (1, 5), (5, 6), (2, 6), (3, 6), (4, 7)]
    adjacent = graph(8, edges)
    assert connected(adjacent) and sorted(map(len, adjacent)) == [1, 3, 3, 5, 5, 5, 5, 5]
    assert len(edges) == 16
    return {'answer': True, 'vertices': 8, 'edges': edges, 'degrees': list(map(len, adjacent))}


def domino():
    results = []
    for start in (0, 1):
        tiles = list(itertools.combinations_with_replacement(range(start, 7), 2))
        degrees = Counter(v for tile in tiles for v in tile)
        odd = [v for v, d in degrees.items() if d % 2]
        results.append({'values': list(range(start, 7)), 'tiles': len(tiles),
                        'degrees': dict(degrees), 'answer': len(odd) in (0, 2)})
    # Check Sol's explicit no-code certificate, without calling its program.
    route = [6,6,0,0,5,5,1,1,4,4,2,2,3,3,6,1,0,2,5,3,4,6,2,1,3,0,4,5,6]
    expected = Counter(itertools.combinations_with_replacement(range(7), 2))
    observed = Counter(tuple(sorted(tile)) for tile in zip(route, route[1:]))
    assert expected == observed
    return {'cases': results, 'sol_no_code_witness_verified': True}


def isolated():
    # Independent finite degree search under the proved no-isolate bound n <= 5.
    candidates = []
    for n in range(1, 6):
        for d in itertools.combinations_with_replacement(range(1, n), n):
            if d.count(3) == 1 and d.count(2) == 1 and d.count(1) <= 2:
                candidates.append({'n': n, 'degrees': d, 'sum': sum(d), 'required': 2 * n + 2})
                assert sum(d) != 2 * n + 2
    # This input is consistent: six active vertices and two isolated vertices, n=8, m=9.
    edges = [(0,1),(0,2),(0,3),(0,4),(1,2),(1,3),(1,4),(2,3),(2,5)]
    degrees = list(map(len, graph(8, edges)))
    assert degrees.count(3) == degrees.count(2) == 1 and degrees.count(1) <= 2
    assert len(edges) == 8 + 1
    return {'answer': True, 'no_isolate_candidates': candidates,
            'consistent_instance_edges': edges, 'consistent_instance_degrees': degrees}


def tunnels():
    edges = [(0, i) for i in range(1, 6)] + [(i, i + 1) for i in range(1, 5)]
    trees = [subset for subset in itertools.combinations(edges, 5) if connected(graph(6, subset))]
    return {'answer': len(trees), 'minimum_edges': 5, 'examined_edge_subsets': 126,
            'all_university_star_included': tuple(edges[:5]) in trees}


def check():
    return {key: function() for key, function in [
        ('g2024-e1-v1-q1', odd_trees), ('g2024-e1-v2-q1', conference),
        ('g2024-e1-v3-q1', degree_existence), ('g2024-e1-v3-q3', domino),
        ('g2024-e1-v4-q1', isolated), ('g2024-e1-v4-q2', tunnels)]}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = check()
    if args.output:
        with args.output.open('x') as output:
            json.dump(result, output, ensure_ascii=False, indent=2)
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
