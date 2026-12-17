"""Synthetic regression tests; not normative EC5 validation."""
import unittest
from beam_golden_slice import BeamInput, analyze_beam, serialize


class BeamGoldenTests(unittest.TestCase):
    def test_reference_case(self):
        r = analyze_beam(BeamInput(4.0, 10.0, "synthetic:beam-001"))
        self.assertAlmostEqual(r.reaction_a_kn, 5.0)
        self.assertAlmostEqual(r.reaction_b_kn, 5.0)
        self.assertAlmostEqual(r.moment_max_kn_m, 10.0)
        self.assertEqual(r.verification_status, "EQUILIBRIUM_PASS")

    def test_zero_load(self):
        r = analyze_beam(BeamInput(4.0, 0.0, "synthetic:zero"))
        self.assertEqual(r.moment_max_kn_m, 0.0)

    def test_invalid_span(self):
        with self.assertRaises(ValueError):
            analyze_beam(BeamInput(0.0, 10.0, "synthetic:invalid"))

    def test_missing_provenance(self):
        with self.assertRaises(ValueError):
            analyze_beam(BeamInput(4.0, 10.0, ""))

    def test_json_contains_provenance(self):
        self.assertIn("synthetic:beam-001", serialize(analyze_beam(BeamInput(4, 10, "synthetic:beam-001"))))


if __name__ == "__main__":
    unittest.main()
