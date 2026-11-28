import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from pipeline.extract import export_table_to_csv, validate_extracted_rows


class FakeClient:
    config = SimpleNamespace(batch_size=2)

    def __init__(self, rows):
        self.rows = rows

    def fetch_rows(self, table, offset=0, limit=None):
        return self.rows[offset:offset + (limit or len(self.rows))]


class ExtractionContractTests(unittest.TestCase):
    def test_valid_rows_have_complete_metadata_and_pass(self):
        rows = [{"id": "e1", "name": "Stay", "type": "Hotel", "status": "active"}]
        with tempfile.TemporaryDirectory() as directory:
            result = export_table_to_csv(FakeClient(rows), "establishments", Path(directory))
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["records_read"], 1)
        self.assertEqual(result["records_extracted"], 1)
        self.assertEqual(result["validation_result"], "PASS")
        self.assertIn("extraction_start_ts", result)
        self.assertIn("extraction_end_ts", result)

    def test_duplicate_primary_key_fails_structural_gate(self):
        rows = [{"id": "e1", "name": "A", "type": "Hotel", "status": "active"},
                {"id": "e1", "name": "B", "type": "Hotel", "status": "active"}]
        result = validate_extracted_rows("establishments", ["id", "name", "type", "status"], rows)
        self.assertEqual(result["validation_result"], "FAIL")
        self.assertEqual(result["duplicate_primary_key_count"], 1)

    def test_missing_required_column_fails_structural_gate(self):
        result = validate_extracted_rows("visitor_reports", ["id", "report_date"], [{"id": "v1", "report_date": "2026-01-01"}])
        self.assertEqual(result["validation_result"], "FAIL")
        self.assertIn("establishment_id", result["missing_columns"])


if __name__ == "__main__":
    unittest.main()
