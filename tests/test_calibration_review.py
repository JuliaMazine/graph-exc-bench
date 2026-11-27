import sys
import json
from unittest.mock import patch
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from finalize_calibration_review import supplementary_checks, save_once
import finalize_calibration_review as review

class CalibrationReviewTests(unittest.TestCase):
    def fixture(self, base, route):
        path=base/'runs/g2024-e1-v3-q3.direct.code.r2/execution/stdout.txt'
        path.parent.mkdir(parents=True)
        path.write_text('Example layout: '+' -> '.join(map(str,route))+'\n')

    def test_exact_witness_and_duplicate_edge_checks(self):
        route=[3,2,6,6,0,3,5,5,1,4,4,0,0,1,1,2,4,5,2,2,0,5,6,3,3,1,6,4,3]
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp);self.fixture(base,route);result=supplementary_checks(base)
        self.assertEqual(result['tunnels']['correct_count'],55)
        self.assertEqual(result['tunnels']['duplicate_edge_slot_count'],89)
        self.assertEqual(result['isolation_seven_isolates']['degrees'].count(0),7)
        self.assertEqual(result['invalid_degree_witness']['degrees']['B'],7)

    def test_repeated_domino_edge_does_not_pass_as_a_certificate(self):
        route=[3,2,6,6,0,3,5,5,1,4,4,0,0,1,1,2,4,5,2,2,0,5,6,3,3,1,6,4,3]
        route[1]=3
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp);self.fixture(base,route)
            with self.assertRaises(AssertionError):supplementary_checks(base)


    def test_json_evidence_round_trip_and_conflicting_rewrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'evidence.json'
            value={1:[(2,3)]}
            save_once(path,value)
            save_once(path,value)
            with self.assertRaises(AssertionError):save_once(path,{1:[(2,4)]})

    def test_failed_collection_without_response_and_repeat_finalization(self):
        from experiment import save, digest
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);base=root/'results/example';out=base/'assessment-20261120'
            out.mkdir(parents=True);(root/'templates').mkdir()
            (root/'templates/scores.csv').write_text((review.ROOT/'templates/scores.csv').read_text())
            rid='g2024-e1-v4-q1.thinking.code.r2';run=base/'runs'/rid;run.mkdir(parents=True)
            unit={'run_id':rid,'task_id':'g2024-e1-v4-q1','track':'code','model_id':'thinking','repetition':2}
            save(base/'order.json',[unit])
            old={'experiment_id':'test','run_id':rid,'task_id':unit['task_id'],'review_status':'pending'}
            save(run/'assessment.json',old);save(run/'metadata.json',{'collection_status':'failed'})
            save(out/'previous-assessments.json',{rid:old})
            save(out/'original-evidence-hashes.json',{rid:{'assessment.json':digest((run/'assessment.json').read_bytes()),'metadata.json':digest((run/'metadata.json').read_bytes())}})
            decision={'math_correct':False,'track_compliant':None,'language_compliant':None,'explanation_score':0,'verdict':'incorrect','notes':'No final answer was submitted.','error_categories':['empty_final_answer'],'subquestions_correct':[False],'response_sha256':None}
            path=root/'decisions.json';save(path,{'reviewer_type':'AI','independent_human_validation':'pending','decisions':{rid:decision}})
            with patch.object(review,'ROOT',root),patch.object(review,'verify_frozen'),patch.object(review,'supplementary_checks',return_value={}),patch('builtins.print'):
                first=review.finalize(base,path)
                original=(run/'assessment.json').read_bytes()
                second=review.finalize(base,path)
            self.assertEqual(first,second)
            self.assertEqual(first['strict_successes'],0)
            self.assertEqual(first['execution_counts'],{'not_run':1})
            self.assertEqual(original,(run/'assessment.json').read_bytes())
            self.assertEqual(json.loads(original)['reviewer_type'],'AI')

if __name__=='__main__':unittest.main()
