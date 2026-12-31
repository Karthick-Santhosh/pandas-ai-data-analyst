import unittest, pandas as pd
from app.analyst import profile, clean, ask
class TestAnalyst(unittest.TestCase):
    def setUp(self):
        self.df=pd.DataFrame({"region":["North","South","North"],"revenue":[100,200,300],"units":[1,2,3]})
    def test_profile(self):
        p=profile(self.df); self.assertEqual(p["rows"],3); self.assertIn("revenue",p["columns"])
    def test_total_by_region(self):
        r=ask(self.df,"total revenue by region"); self.assertEqual(r["value"]["North"],400)
    def test_average(self):
        r=ask(self.df,"average revenue"); self.assertEqual(r["value"],200)
    def test_clean_fills_missing(self):
        df=pd.DataFrame({"x":[1.0,None,3.0]}); self.assertFalse(clean(df)["x"].isna().any())
    def test_no_code_exec(self):
        r=ask(self.df,"__import__('os').system('echo hacked')")
        self.assertNotIn("hacked",str(r))
if __name__=="__main__": unittest.main()
