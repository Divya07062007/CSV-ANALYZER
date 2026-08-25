"""
Unit test suite to verify backend data processing and system telemetry logic.
"""

import os
import sys
import unittest
import pandas as pd
import numpy as np

# Ensure project root is in python path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from utils.file_processing import (
    format_file_size,
    read_csv_file,
    get_file_metadata,
    analyze_dataframe,
    clean_dataframe,
    convert_df_to_csv_bytes,
)
from utils.system_info import get_all_system_info


class TestFileProcessing(unittest.TestCase):
    def setUp(self):
        self.sample_csv_path = os.path.join(project_root, "sample_data", "sample.csv")

    def test_sample_csv_loading(self):
        with open(self.sample_csv_path, "rb") as f:
            df, error = read_csv_file(f)
        self.assertIsNone(error)
        self.assertIsNotNone(df)
        self.assertEqual(df.shape, (20, 6))

    def test_file_metadata(self):
        with open(self.sample_csv_path, "rb") as f:
            df, _ = read_csv_file(f)
            metadata = get_file_metadata(f, df)
        self.assertEqual(metadata["row_count"], 20)
        self.assertEqual(metadata["col_count"], 6)
        self.assertTrue("KB" in metadata["file_size_formatted"] or "Bytes" in metadata["file_size_formatted"])

    def test_data_analysis(self):
        with open(self.sample_csv_path, "rb") as f:
            df, _ = read_csv_file(f)
        analysis = analyze_dataframe(df)
        self.assertEqual(analysis["duplicate_count"], 2)
        self.assertEqual(analysis["total_missing_cells"], 5)
        self.assertIn("Salary", analysis["numeric_columns"])
        self.assertIn("Department", analysis["categorical_columns"])

    def test_data_cleaning(self):
        with open(self.sample_csv_path, "rb") as f:
            df, _ = read_csv_file(f)
        cleaned_df, report = clean_dataframe(df, remove_duplicates=True, remove_missing=True)
        self.assertEqual(report["duplicates_removed"], 2)
        self.assertEqual(report["missing_rows_removed"], 5)
        self.assertEqual(report["final_rows"], 13)
        self.assertEqual(cleaned_df.isnull().sum().sum(), 0)
        self.assertEqual(cleaned_df.duplicated().sum(), 0)

    def test_csv_bytes_conversion(self):
        df = pd.DataFrame({"A": [1, 2], "B": [3, 4]})
        csv_bytes = convert_df_to_csv_bytes(df)
        self.assertIsInstance(csv_bytes, bytes)
        self.assertTrue(b"A,B" in csv_bytes)


class TestSystemInfo(unittest.TestCase):
    def test_system_metrics_retrieval(self):
        info = get_all_system_info()
        self.assertIn("os", info)
        self.assertIn("python", info)
        self.assertIn("cpu", info)
        self.assertIn("memory", info)
        self.assertIn("disk", info)
        
        # Verify OS values are non-empty
        self.assertTrue(len(info["os"]["system"]) > 0)
        self.assertTrue(len(info["python"]["version"]) > 0)
        self.assertGreater(info["cpu"]["logical_cores"], 0)
        self.assertGreater(info["memory"]["total_bytes"], 0)
        self.assertGreater(info["disk"]["total_bytes"], 0)


if __name__ == "__main__":
    unittest.main()
