import unittest
import tempfile
from pathlib import Path
from studio import make_plan, validate_shot, export_csv

class PlannerTests(unittest.TestCase):
    def test_defaults(self):
        s = validate_shot({'id':'a','prompt':'forest'})
        self.assertEqual(s['frames'], 144)
        self.assertEqual(s['width'], 1080)
    def test_invalid_fps(self):
        with self.assertRaises(ValueError):
            validate_shot({'id':'a','prompt':'forest','fps':0})
    def test_duplicate_ids(self):
        shot = {'id':'a','prompt':'forest'}
        with self.assertRaises(ValueError):
            make_plan({'shots':[shot,shot]})
    def test_totals(self):
        plan = make_plan({'shots':[{'id':'a','prompt':'forest','seconds':4},{'id':'b','prompt':'lab','seconds':6}]})
        self.assertEqual(plan['total_seconds'],10)
        self.assertEqual(plan['total_frames'],240)
    def test_csv(self):
        plan = make_plan({'shots':[{'id':'a','prompt':'=1+1'}]})
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'plan.csv'
            export_csv(plan,path)
            self.assertIn("'=1+1",path.read_text())
    def test_empty(self):
        with self.assertRaises(ValueError):
            make_plan({'shots':[]})

if __name__ == '__main__':
    unittest.main()
