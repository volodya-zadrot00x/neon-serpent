"""Unit-тесты для game.storage.

Все тесты работают во временном каталоге (tempfile.TemporaryDirectory)
и никогда не трогают настоящий results/results.json.
"""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from game import storage


class StorageRoundTripTest(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp_dir.name) / "results.json"

    def tearDown(self):
        self.tmp_dir.cleanup()

    def _make_result(self, **overrides):
        result = {
            "player": "Алекс",
            "timestamp": "2026-12-04T13:00:00+03:00",
            "difficulty": "normal",
            "score": 30,
            "outcome": "lost",
        }
        result.update(overrides)
        return result

    def test_load_missing_file_returns_empty_list(self):
        self.assertEqual(storage.load_results(self.path), [])

    def test_save_and_load_round_trip_utf8(self):
        result = self._make_result()
        storage.save_result(result, self.path)
        loaded = storage.load_results(self.path)
        self.assertEqual(loaded, [result])

        raw_text = self.path.read_text(encoding="utf-8")
        self.assertIn("Алекс", raw_text)

    def test_save_multiple_results_not_lost(self):
        for score in (10, 20, 30):
            storage.save_result(self._make_result(score=score), self.path)
        loaded = storage.load_results(self.path)
        self.assertEqual(len(loaded), 3)
        self.assertEqual([r["score"] for r in loaded], [10, 20, 30])

    def test_get_best_score_max_and_empty(self):
        self.assertEqual(storage.get_best_score([]), 0)
        results = [self._make_result(score=s) for s in (5, 40, 15)]
        self.assertEqual(storage.get_best_score(results), 40)

    def test_save_creates_directory(self):
        nested_path = Path(self.tmp_dir.name) / "nested" / "results.json"
        storage.save_result(self._make_result(), nested_path)
        self.assertTrue(nested_path.exists())


class StorageErrorHandlingTest(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp_dir.name) / "results.json"

    def tearDown(self):
        self.tmp_dir.cleanup()

    def _make_result(self, **overrides):
        result = {
            "player": "Alex",
            "timestamp": "2026-12-04T13:00:00+03:00",
            "difficulty": "normal",
            "score": 30,
            "outcome": "lost",
        }
        result.update(overrides)
        return result

    def test_load_corrupted_json_raises_value_error(self):
        self.path.write_text("{not valid json", encoding="utf-8")
        with self.assertRaises(ValueError):
            storage.load_results(self.path)

    def test_load_wrong_schema_raises_value_error(self):
        self.path.write_text(json.dumps({"not": "a list"}), encoding="utf-8")
        with self.assertRaises(ValueError):
            storage.load_results(self.path)

    # Дефект D-2 (game/storage.py): если в JSON difficulty - список, проверка
    # "in SPEEDS" падает с TypeError (unhashable), а контракт требует
    # ValueError. Убрать декоратор после исправления.
    @unittest.expectedFailure
    def test_load_unhashable_difficulty_raises_value_error(self):
        record = self._make_result(difficulty=["normal"])
        self.path.write_text(json.dumps([record]), encoding="utf-8")
        with self.assertRaises(ValueError):
            storage.load_results(self.path)

    def test_save_does_not_overwrite_corrupted_file(self):
        corrupted_text = "{not valid json"
        self.path.write_text(corrupted_text, encoding="utf-8")
        with self.assertRaises(ValueError):
            storage.save_result(self._make_result(), self.path)
        self.assertEqual(self.path.read_text(encoding="utf-8"), corrupted_text)

    def test_save_invalid_fields_raise(self):
        invalid_cases = {
            "negative score": self._make_result(score=-5),
            "bool score": self._make_result(score=True),
            "unknown outcome": self._make_result(outcome="draw"),
            "unknown difficulty": self._make_result(difficulty="impossible"),
            "empty player": self._make_result(player=""),
            "timestamp without offset": self._make_result(timestamp="2026-12-04T13:00:00"),
        }
        for label, result in invalid_cases.items():
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    storage.save_result(result, self.path)

    @patch("game.storage.os.replace", side_effect=OSError("disk error"))
    def test_save_access_error_via_mock_oserror(self, _mock_replace):
        # storage пишет во временный файл и подменяет основной через
        # os.replace — именно там имитируем ошибку доступа.
        with self.assertRaises(OSError):
            storage.save_result(self._make_result(), self.path)
        self.assertFalse(self.path.exists())
        leftovers = [p.name for p in Path(self.tmp_dir.name).glob("*.tmp")]
        self.assertEqual(leftovers, [])


if __name__ == "__main__":
    unittest.main()
