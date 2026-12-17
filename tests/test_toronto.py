from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import toronto as t


class TorontoTests(unittest.TestCase):
    def test_ids_not_export_order(self):
        a=t.series(b'_id,BranchCode,Year,Visits\n1,ABC,2023,0\n2,XYZ,2023,15\n','Visits',2026)
        b=t.series(b'Year,BranchCode,Circulation,_id\n2023,XYZ,301,1\n2023,ABC,140,2\n','Circulation',2026)
        joined={k:(a[k],b[k]) for k in a}
        self.assertEqual(joined,{('ABC',2023):(0,140),('XYZ',2023):(15,301)})

    def test_malformed_rows_require_review(self):
        header=b'_id,Year,BranchCode,Visits\n'
        for row in (b'1,2025,CL,5\n2,2025,CL,8\n',b'1,2027,CL,0',b'1,2024,CL,1.99',
                    b'1,2024,CL,127,extra',b'1,2024,CL,',b'1,2024,,1'):
            with self.assertRaises(ValueError):
                t.series(header+row,'Visits',2026)

    def test_retention_and_independent_totals(self):
        data=json.loads(t.TARGET.read_text())
        t.validate(data,data)
        self.assertEqual([2019,None,14190],next(r for r in data['branches']['WY']['rows'] if r[0]==2019))
        self.assertEqual([2024,151483.5271],next(r[:2] for r in data['branches']['HP']['rows'] if r[0]==2024))
        self.assertEqual(data['branches']['PE']['successor'],'JT')
        self.assertNotIn('VIR',data['branches'])
        self.assertIn('TM',data['other'])
        broken=deepcopy(data)
        broken['sources']['visits']['metadata']='2000-01-01'
        with self.assertRaisesRegex(ValueError,'catalogue date'):
            t.validate(broken,data)
        broken=deepcopy(data)
        broken['totals']['loans'][1]-=1
        with self.assertRaisesRegex(ValueError,'totals'):
            t.validate(broken,data)
        broken=deepcopy(data)
        row=broken['branches']['CL']['rows'][0]
        broken['totals']['visits'][0]-=1
        broken['totals']['visits'][1]-=row[1]
        row[1]=None
        with self.assertRaisesRegex(ValueError,'disappeared'):
            t.validate(broken,data)

    def test_reviewed_notes_and_example_codes(self):
        config=json.loads((ROOT/'web/toronto-branches/context.json').read_text())
        data=json.loads(t.TARGET.read_text())
        for key in [config['start'],*config['examples']]:
            self.assertIn(key,data['branches'])
        for key,start,end,label,*source in config['branches']:
            self.assertIn(key,data['branches'])
            self.assertLessEqual(start,end)
            if source:
                self.assertTrue(source[0].startswith('https://tpl.ca/'))
