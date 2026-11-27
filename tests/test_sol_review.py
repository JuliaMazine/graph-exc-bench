import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from finalize_sol_review import verify_route, verify_degree_edges, verify_tree_edges, strict_success
from check_pilot_references import graph, tree_key


class SolReviewTests(unittest.TestCase):
    def test_domino_route_requires_exact_tile_multiset(self):
        route=[0,0,1,1,2,2,4,4,1,5,5,6,6,1,3,3,2,5,3,4,6,3,0,4,5,0,2,6,0]
        self.assertTrue(verify_route(route)['all_28_tiles_once'])
        route[4]=3
        with self.assertRaises(AssertionError): verify_route(route)

    def test_degree_witness_rejects_wrong_edges(self):
        from itertools import combinations
        edges=list(combinations(range(5),2))+[(0,5),(1,5),(2,6),(3,6),(4,7),(5,6)]
        self.assertTrue(verify_degree_edges(edges)['connected'])
        with self.assertRaises(AssertionError): verify_degree_edges(edges[:-1])

    def test_tree_witness_requires_odd_degrees(self):
        edges=[(0,i) for i in range(1,10)]
        key=tree_key(graph(10,edges))
        self.assertEqual(verify_tree_edges(edges,{key}),key)
        edges[-1]=(1,9)
        with self.assertRaises(AssertionError): verify_tree_edges(edges,{key})

    def test_strict_success_requires_language_track_and_execution(self):
        metadata={'collection_status':'collected'}
        decision={'math_correct':True,'language_compliant':True,'track_compliant':True}
        self.assertTrue(strict_success(metadata,decision,'code','passed'))
        self.assertFalse(strict_success(metadata,decision,'code','wrong_output'))
        for field in decision:
            self.assertFalse(strict_success(metadata,dict(decision,**{field:False}),'code','passed'))


if __name__=='__main__': unittest.main()
