import unittest

import pandas as pd

from src.data_cleaning import clean_retail_data


class CleanRetailDataTests(unittest.TestCase):
    def test_cleans_rows_and_preserves_return_information(self):
        source = pd.DataFrame(
            {
                "Invoice": ["100", "100", "C101", "102", "103", "104"],
                "StockCode": ["A", "A", "B", "C", "D", "E"],
                "Description": [
                    " Widget ",
                    " Widget ",
                    " Return item ",
                    "   ",
                    "Broken date",
                    None,
                ],
                "Quantity": [2, 2, -1, 1, 1, 1],
                "InvoiceDate": [
                    "2010-12-01",
                    "2010-12-01",
                    "2010-12-02",
                    "2010-12-03",
                    "not-a-date",
                    "2010-12-04",
                ],
                "Price": [3.0, 3.0, 3.0, 5.0, 1.0, 2.0],
                "Customer ID": [123.0, 123.0, None, 124.0, 125.0, 126.0],
                "Country": ["UK", "UK", "UK", "UK", "UK", "UK"],
            }
        )
        original = source.copy(deep=True)

        cleaned = clean_retail_data(source)

        self.assertEqual(len(cleaned), 2)
        self.assertEqual(cleaned["description"].tolist(), ["Widget", "Return item"])
        self.assertEqual(cleaned["revenue"].tolist(), [6.0, -3.0])
        self.assertEqual(cleaned["is_cancellation"].tolist(), [False, True])
        self.assertEqual(cleaned["is_return"].tolist(), [False, True])
        self.assertTrue(pd.isna(cleaned.iloc[1]["customer_id"]))
        self.assertEqual(cleaned["day_of_week"].tolist(), ["Wednesday", "Thursday"])
        pd.testing.assert_frame_equal(source, original)

    def test_reports_missing_required_columns(self):
        with self.assertRaisesRegex(ValueError, "missing required columns"):
            clean_retail_data(pd.DataFrame({"Invoice": ["100"]}))


if __name__ == "__main__":
    unittest.main()
