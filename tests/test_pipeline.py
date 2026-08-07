from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from forexgpt.cli import run_pipeline


class PipelineTests(unittest.TestCase):
    def test_pipeline_runs_on_bundled_data(self) -> None:
        project_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp_dir:
            summary = run_pipeline(project_root / "data" / "raw", Path(temp_dir))
            self.assertGreater(summary["rows"]["signals"], 0)
            self.assertIn("latest_signal", summary)
            self.assertIn("backtest_metrics", summary)


if __name__ == "__main__":
    unittest.main()

