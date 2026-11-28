import json
import tempfile
import unittest
from pathlib import Path

from test_load import LoadTests
from pipeline.load import load


class PreloadValidationTests(unittest.TestCase):
    def test_record_count_mismatch_is_rejected_before_write(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            input_dir, handover = LoadTests().fixture(root)
            payload = json.loads(handover.read_text())
            payload["record_counts"]["visitor_reports"] = 99
            handover.write_text(json.dumps(payload), encoding="utf-8")
            result = load(input_dir, handover, root / "target.sqlite", root / "logs", "LOAD_BAD_COUNT")
            self.assertEqual(result["acceptance_decision"], "REJECTED")
            self.assertIn("record count mismatch", result["errors"][0]["error_message"])


if __name__ == "__main__":
    unittest.main()
