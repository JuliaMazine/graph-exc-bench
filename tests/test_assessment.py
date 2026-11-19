import itertools
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from assess_code import extract
from check_pilot_references import bipartite_flow, check, connected, graph, tree_key


class AssessmentTests(unittest.TestCase):
    def test_reference_results_and_constructive_certificates(self):
        results = check()
        self.assertEqual(results['g2024-e1-v1-q1']['answer'], 7)
        self.assertEqual(results['g2024-e1-v1-q1']['all_unlabeled_tree_counts_n1_to_n10'],
                         [1, 1, 1, 2, 3, 6, 11, 23, 47, 106])
        self.assertEqual(results['g2024-e1-v2-q1']['feasible_partitions'], [])
        self.assertEqual(results['g2024-e1-v4-q2']['answer'], 55)
        for edges in results['g2024-e1-v1-q1']['witness_edges_zero_based']:
            adjacent = graph(10, edges)
            self.assertTrue(connected(adjacent))
            self.assertEqual(len(edges), 9)
            self.assertTrue(all(len(neighbors) % 2 for neighbors in adjacent))

    def test_tree_key_is_label_independent(self):
        edges = [(0, 1), (1, 2), (1, 3), (3, 4)]
        expected = tree_key(graph(5, edges))
        for permutation in itertools.permutations(range(5)):
            self.assertEqual(expected, tree_key(graph(5, [(permutation[a], permutation[b]) for a, b in edges])))

    def test_bipartite_capacity_check_rejects_balanced_but_impossible_degrees(self):
        self.assertEqual(bipartite_flow([2, 1], [2, 1]), 3)
        self.assertLess(bipartite_flow([3, 3, 1], [3, 3, 1]), 7)

    def test_extraction_preserves_source_and_does_not_execute(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            source = 'raise AssertionError("must not execute during extraction")\n'
            (run / 'response.txt').write_text('```python\n' + source + '```\n\nJustification.\n')
            self.assertEqual(extract(run).read_text(), source)

    def test_multiple_code_blocks_are_not_silently_selected(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            (run / 'response.txt').write_text('```python\nprint(1)\n```\n```python\nprint(2)\n```\n')
            with self.assertRaisesRegex(ValueError, 'found 2'):
                extract(run)


if __name__ == '__main__':
    unittest.main()
