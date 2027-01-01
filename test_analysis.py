import csv
import unittest
from analyze import ROOT, classify, group_cells, summarize


def sample(v, r, attempt=1):
    return dict(lot="A", cell_id="001", attempt=attempt, ocv_v=v, acir_mohm=r)


class BatteryTests(unittest.TestCase):
    def test_inclusive_limits(self):
        for v in (3.2, 3.4):
            for r in (10, 20):
                self.assertEqual(classify(sample(v, r)), "PASS")

    def test_failures(self):
        self.assertEqual(classify(sample(3.19, 15)), "OCV")
        self.assertEqual(classify(sample(3.3, 21)), "ACIR")
        self.assertEqual(classify(sample(3.41, 9)), "OCV+ACIR")

    def test_invalid(self):
        for value in ("", "bad", "NaN", "inf", None):
            self.assertEqual(classify(sample(value, 15)), "INVALID")

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            group_cells([sample(3.3, 12)] * 2)

    def test_missing_first_attempt(self):
        with self.assertRaises(ValueError):
            group_cells([sample(3.3, 12, 2)])

    def test_latest_not_best_or_last_row(self):
        cells = group_cells([sample(3.3, 22, 2), sample(3.3, 12)])
        result = summarize(list(cells.values()))
        self.assertEqual((result["first_pass"], result["latest_pass"]), (1, 0))

    def test_example_data(self):
        with (ROOT / "measurements.csv").open() as file:
            cells = group_cells(csv.DictReader(file))
        result = summarize(list(cells.values()))
        self.assertEqual((result["cells"], result["first_pass"], result["latest_pass"]),
                         (60, 53, 57))
        self.assertEqual(result["retested_cells"], 7)
