import sys, unittest, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'assets'))
from kernel import beam_udl
class TestBeam(unittest.TestCase):
    def test_golden(self):
        r = beam_udl(4000, 10, 200000, 100000000)
        self.assertAlmostEqual(r['reaction_left_N'], 20000)
        self.assertAlmostEqual(r['reaction_right_N'], 20000)
        self.assertAlmostEqual(r['max_sagging_moment_Nmm'], 20000000)
        self.assertAlmostEqual(r['max_downward_deflection_mm'], 1.6666666666666667)
    def test_equilibrium(self):
        r = beam_udl(3000, 4, 11000, 80000000)
        self.assertEqual(r['reaction_left_N'] + r['reaction_right_N'], 12000)
    def test_scaling(self):
        a = beam_udl(1000, 1, 200000, 1000000); b = beam_udl(2000, 1, 200000, 1000000)
        self.assertAlmostEqual(b['max_downward_deflection_mm'] / a['max_downward_deflection_mm'], 16)
    def test_zero(self):
        self.assertEqual(beam_udl(1, 0, 1, 1)['max_downward_deflection_mm'], 0)
    def test_invalid(self):
        for args in [(0,1,1,1),(1,-1,1,1),(1,1,0,1),(1,1,1,-1),(math.nan,1,1,1),(True,1,1,1)]:
            with self.subTest(args=args), self.assertRaises(ValueError): beam_udl(*args)
if __name__ == '__main__': unittest.main()
