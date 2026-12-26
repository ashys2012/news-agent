"""Unit tests for JSON-backed sentiment history."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import memory_tool


class MemoryToolTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.memory_file = Path(self.temp_dir.name) / "memory" / "memory.json"
        self.memory_file.parent.mkdir(parents=True)

        self.memory_file_patcher = patch.object(
            memory_tool,
            "MEMORY_FILE",
            os.fspath(self.memory_file),
        )
        self.memory_file_patcher.start()
        self.addCleanup(self.memory_file_patcher.stop)

    def write_memory(self, data: object) -> None:
        self.memory_file.write_text(json.dumps(data), encoding="utf-8")

    def test_loads_default_memory_when_file_is_missing(self) -> None:
        self.assertFalse(self.memory_file.exists())

        self.assertEqual(
            memory_tool._load_memory(),
            {"companies_analysed": [], "sentiment_history": {}},
        )

    def test_loads_default_memory_when_file_is_empty(self) -> None:
        self.memory_file.touch()

        self.assertEqual(
            memory_tool._load_memory(),
            {"companies_analysed": [], "sentiment_history": {}},
        )

    def test_loads_valid_json(self) -> None:
        stored_data = {
            "companies_analysed": ["Acme"],
            "sentiment_history": {"Acme": [{"overall": 0.5}]},
        }
        self.write_memory(stored_data)

        self.assertEqual(memory_tool._load_memory(), stored_data)

    def test_saves_analysis_and_preserves_existing_company_history(self) -> None:
        old_entry = {
            "date": "2026-01-01",
            "headlines_analysed": 2,
            "scores": [1, 0],
            "overall": 0.5,
        }
        self.write_memory(
            {
                "companies_analysed": ["Acme"],
                "sentiment_history": {"Acme": [old_entry]},
            }
        )

        result = memory_tool.remember_analysis("Acme", [1, 1, 0])

        stored_data = json.loads(self.memory_file.read_text(encoding="utf-8"))
        self.assertEqual(stored_data["companies_analysed"], ["Acme"])
        self.assertEqual(stored_data["sentiment_history"]["Acme"][0], old_entry)
        self.assertEqual(
            stored_data["sentiment_history"]["Acme"][1]["scores"],
            [1, 1, 0],
        )
        self.assertEqual(stored_data["sentiment_history"]["Acme"][1]["overall"], 0.67)
        self.assertIn("Saved analysis for Acme", result)

    def test_recalling_unknown_company_returns_no_memory_message(self) -> None:
        self.assertEqual(
            memory_tool.recall_company("Unknown Co"),
            "No memory found for Unknown Co.",
        )

    def test_trend_with_insufficient_history_returns_message(self) -> None:
        self.write_memory(
            {
                "companies_analysed": ["Acme"],
                "sentiment_history": {"Acme": [{"overall": 0.2}]},
            }
        )

        self.assertEqual(
            memory_tool.get_trend("Acme"),
            "Not enough data to trend Acme. Need at least 2 runs.",
        )

    def test_trend_reports_improving_direction(self) -> None:
        self.assertEqual(
            self.trend_for(0.2, 0.7),
            "Acme sentiment is improving. Previous score: 0.2, Latest score: 0.7, Change: 0.5",
        )

    def test_trend_reports_worsening_direction(self) -> None:
        self.assertEqual(
            self.trend_for(0.7, 0.2),
            "Acme sentiment is worsening. Previous score: 0.7, Latest score: 0.2, Change: -0.5",
        )

    def test_trend_reports_unchanged_direction(self) -> None:
        self.assertEqual(
            self.trend_for(0.4, 0.4),
            "Acme sentiment is unchanged. Previous score: 0.4, Latest score: 0.4, Change: 0.0",
        )

    def test_empty_scores_raise_zero_division_error(self) -> None:
        with self.assertRaises(ZeroDivisionError):
            memory_tool.remember_analysis("Acme", [])

        # The calculation fails before persistence, so no memory file is created.
        self.assertFalse(self.memory_file.exists())

    def test_malformed_json_raises_json_decode_error(self) -> None:
        self.memory_file.write_text("{invalid json", encoding="utf-8")

        with self.assertRaises(json.JSONDecodeError):
            memory_tool._load_memory()

    def trend_for(self, previous: float, latest: float) -> str:
        self.write_memory(
            {
                "companies_analysed": ["Acme"],
                "sentiment_history": {
                    "Acme": [{"overall": previous}, {"overall": latest}]
                },
            }
        )
        return memory_tool.get_trend("Acme")


if __name__ == "__main__":
    unittest.main()
