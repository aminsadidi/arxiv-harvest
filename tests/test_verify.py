"""python3 -m unittest discover tests"""
import unittest
from harvest import verify as V


class ValueInQuote(unittest.TestCase):
    def test_kept(self):
        for v, q in [(3.2e-6, r"alpha = 3.2 \times 10^{-6} /K"), (3.2e-6, "alpha = 3.2 × 10−6 K−1"), (3.2e-6, "3.2e-6 per K"),
                     (-5, "shift of −5 nm"), (1200, "rate of 1,200 pairs"), (13243.2, "13,243.2% W⁻¹ for compressed-pulse pumping"),
                     (2.5e-19, r"$n_2$\,$\approx$\,2.5\,$\times$\,10$^{-19}$\,m$^2$/W"), (5.53e-4, r"\(g^{(2)}(0) = (5.53 \pm 0.46)\times 10^{-4}\)"), (0.45, "efficiency of 0,45 %"), (52.3, "at 52.3 °C")]:
            self.assertTrue(V.value_in_quote(v, q), (v, q))

    def test_rejected(self):
        for v, q in [(3.2e6, "crystal of 3.2 mm, 6 samples"), (-5, "shift of 5 nm"), (3.2e-6, r"3.2 \times 10^{-5}"), (52.4, "at 52.3 °C")]:
            self.assertFalse(V.value_in_quote(v, q), (v, q))


class CheckRow(unittest.TestCase):
    def setUp(self):
        self.idx = V.paper_index({"pages": ["The phase-matching temperature was measured to be 52.3 °C for the 1064 nm pump."], "tex": ""})

    def row(self, **k):
        r = {"arxiv_id": "2101.00001v2", "page": "1", "quantity": "pm_temperature", "value": "52.3", "measured": "yes",
             "quote": "phase-matching temperature was measured to be 52.3 °C"}
        r.update(k); return r

    def test_ok(self):
        r = self.row(); self.assertIsNone(V.check_row(r, self.idx, "lab")); self.assertEqual(r["arxiv_id"], "2101.00001")

    def test_reasons(self):
        self.assertEqual(V.check_row(self.row(measured="no"), self.idx, "lab"), "not marked measured")
        self.assertEqual(V.check_row(self.row(quote="measured to be 52.3 °C at 1550 nm"), self.idx, "lab"), "quote not found in paper")
        self.assertEqual(V.check_row(self.row(value="53.2"), self.idx, "lab"), "value not in quote")
        self.assertEqual(V.check_row(self.row(quantity="speed"), self.idx, "lab"), "unknown quantity 'speed'")

    def test_rescued(self):
        r = self.row(pump_um="1064 nm"); self.assertIsNone(V.check_row(r, self.idx, "lab")); self.assertEqual(r["pump_um"], "1.064")
        r = self.row(pump_um="CW laser"); self.assertIsNone(V.check_row(r, self.idx, "lab")); self.assertEqual(r["pump_um"], "")
        idx = V.paper_index({"pages": ["the peak nonlinear efficiency measured as 1600±100%/W at 1550 nm."], "tex": ""})
        r = self.row(quantity="normalized_efficiency", value="1600", quote=r"the peak nonlinear efficiency measured as $1600\pm100\%/W$")
        self.assertIsNone(V.check_row(r, idx, "lab")); self.assertIn("without markup", r["note"])
        idx = V.paper_index({"pages": ["the maximum conversion efficiency is −35.45 dB here"], "tex": ""})
        r = self.row(quantity="conversion_efficiency", value="−35.45", quote="the maximum conversion efficiency is −35.45 dB")
        self.assertIsNone(V.check_row(r, idx, "lab")); self.assertEqual(r["value"], "-35.45")


if __name__ == "__main__":
    unittest.main()


def test_qualifier_latex_tie():
    from harvest.verify import qualifier
    assert qualifier("9.6~nm ($e$), 15.5~nm ($o$)") == ""
    assert qualifier("shown in Fig.~3 is 5 nm") == ""
    assert qualifier("T\\approx 57.5~^{\\circ}C") == "approx"
    assert qualifier("~5 nm wide") == "approx"
    assert qualifier("$\\sim$ 42.6\\%") == "approx"
    assert qualifier("more than 10 W") == "lower_bound"
