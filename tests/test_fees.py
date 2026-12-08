import unittest
from decimal import Decimal

from app.fees import calculate_fee


class TestCalculateFee(unittest.TestCase):
    def test_expected_fee_cases(self):
        self.assertEqual(calculate_fee(10.00), Decimal("2.00"))
        self.assertEqual(calculate_fee(50.00), Decimal("2.00"))
        self.assertEqual(calculate_fee(66.67), Decimal("2.00"))
        self.assertEqual(calculate_fee(100.00), Decimal("3.00"))
        self.assertEqual(calculate_fee(1000.00), Decimal("30.00"))

    def test_rejects_out_of_range_amounts(self):
        with self.assertRaises(ValueError):
            calculate_fee(9.99)
        with self.assertRaises(ValueError):
            calculate_fee(1000.01)


if __name__ == "__main__":
    unittest.main()
