import unittest
from converter import CurrencyConverter


class TestCurrencyConverter(unittest.TestCase):
    def setUp(self):
        self.conv = CurrencyConverter("USD")
        self.conv.is_live = False
        self.conv.rates = {
            "USD": 1.0,
            "PHP": 58.0,
            "EUR": 0.92,
            "JPY": 150.0,
            "GBP": 0.79,
        }

    def test_convert_and_history_and_summary(self):
        val = self.conv.convert(100, "USD", "PHP")
        self.assertEqual(val, 5800.0)
        self.assertEqual(len(self.conv.history), 1)

        summary = self.conv.get_summary()
        self.assertEqual(summary["total_conversions"], 1)
        self.assertEqual(summary["from_counts"], {"USD": 1})
        self.assertEqual(summary["to_counts"], {"PHP": 1})

    def test_invalid_amount_raises(self):
        with self.assertRaises(ValueError):
            self.conv.convert(0, "USD", "PHP")
        with self.assertRaises(ValueError):
            self.conv.convert(-25, "USD", "PHP")

    def test_unsupported_currency_raises(self):
        with self.assertRaises(ValueError):
            self.conv.convert(10, "USD", "XYZ")

    def test_clear_history(self):
        self.conv.convert(50, "USD", "EUR")
        self.conv.clear_history()
        self.assertEqual(self.conv.history, [])
        self.assertEqual(self.conv.get_summary()["total_conversions"], 0)


if __name__ == "__main__":
    unittest.main()
