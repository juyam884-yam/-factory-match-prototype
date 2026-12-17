import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from matcher import load_factories, parse_minimum_order, recommend_factories

class FactoryMatchingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.factories = load_factories()

    def match(self, name, qty, unit, material=""):
        return recommend_factories(self.factories, name, qty, unit, material)

    def test_demo_data_has_four_fictional_factories(self):
        self.assertEqual(len(self.factories), 4)
        self.assertEqual(self.factories[0].factory_id, "D-01")

    def test_tee_has_zero_candidates(self):
        result = self.match("티셔츠", 500, "장", "면")
        self.assertEqual(len(result.candidates), 0)
        self.assertEqual(result.product_matches, 0)
        self.assertFalse(result.material_confirmed)

    def test_candle_300_pieces_matches_factory_d01(self):
        self.assertEqual([x.factory.factory_id for x in self.match("캔들", 300, "개").candidates], ["D-01"])

    def test_pouch_200_sheets_matches_d03(self):
        self.assertEqual([x.factory.factory_id for x in self.match("파우치", 200, "장").candidates], ["D-03"])

    def test_mug_200_pieces_matches_d02(self):
        self.assertEqual([x.factory.factory_id for x in self.match("머그컵", 200, "개").candidates], ["D-02"])

    def test_moq_below_threshold_rejected(self):
        self.assertEqual(len(self.match("캔들", 299, "개").candidates), 0)

    def test_unit_mismatch_rejected_not_converted(self):
        self.assertEqual(len(self.match("캔들", 300, "장").candidates), 0)

    def test_soap_400_matches_d04(self):
        self.assertEqual([x.factory.factory_id for x in self.match("수제비누", 400, "개").candidates], ["D-04"])

    def test_invalid_quantity(self):
        with self.assertRaises(ValueError):
            self.match("비누", 0, "개")

    def test_unit_parse(self):
        self.assertEqual(parse_minimum_order("500kg"), (500, "kg"))
        self.assertEqual(parse_minimum_order("3000m"), (3000, "m"))

if __name__ == "__main__":
    unittest.main()
