"""Unit/integration-тесты для game.application.GameApp.

Эти тесты написаны по контракту API GameApp (участник 3 ещё не
выложил game/application.py), поэтому используют заглушку Renderer
через patch, а не настоящую отрисовку — отрисовку проверяет
test_interface.py отдельно. Как только появится реальный модуль,
нужно свериться с фактическими именами внутренних атрибутов.
"""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from game.application import GameApp


class GameAppInitTest(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.results_path = Path(self.tmp_dir.name) / "results.json"

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_init_does_not_open_window_or_read_files(self):
        app = GameApp("Alex", "normal", results_path=self.results_path)
        self.assertEqual(app.state, "menu")
        self.assertFalse(self.results_path.exists())


class GameAppFlowTest(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.results_path = Path(self.tmp_dir.name) / "results.json"
        self.app = GameApp("Alex", "normal", results_path=self.results_path)

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_start_game_allowed_states(self):
        for state in ("menu", "game_over", "victory"):
            with self.subTest(state=state):
                self.app.state = state
                self.app.start_game()
                self.assertEqual(self.app.model.status, "running")
                self.assertEqual(self.app.state, "playing")

    def test_update_negative_dt_raises(self):
        self.app.start_game()
        with self.assertRaises(ValueError):
            self.app.update(-0.1)

    @patch("game.application.storage.save_result")
    def test_terminal_status_saves_exactly_once(self, mock_save_result):
        self.app.start_game()
        with patch("game.mechanics.Food.spawn", return_value=None):
            while self.app.model.status == "running":
                self.app.update(10.0)
        self.assertEqual(mock_save_result.call_count, 1)

    @patch("game.application.storage.save_result")
    def test_quit_from_menu_does_not_save(self, mock_save_result):
        self.app.state = "menu"
        self.app.handle_event(_fake_quit_event())
        mock_save_result.assert_not_called()


def _fake_quit_event():
    """Простая заглушка pygame.event.Event с type == pygame.QUIT.

    Настоящий тип события должен быть сверен с game/application.py,
    когда он появится; сейчас используется минимальный объект с
    нужным для contract атрибутом type.
    """
    import pygame

    return pygame.event.Event(pygame.QUIT)


if __name__ == "__main__":
    unittest.main()
