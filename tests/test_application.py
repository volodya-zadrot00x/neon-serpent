"""Тесты для game.application.GameApp.

Используют реальные GameModel и storage во временном каталоге.
Для детерминизма результат step() подменяется через patch.object,
а окно pygame работает на заглушке SDL (dummy-драйвер).
"""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import PropertyMock, patch

import pygame

from game import storage
from game.application import GameApp

_SAVED_ENV = {}


def setUpModule():
    for name in ("SDL_VIDEODRIVER", "SDL_AUDIODRIVER"):
        _SAVED_ENV[name] = os.environ.get(name)
        os.environ[name] = "dummy"


def tearDownModule():
    for name, value in _SAVED_ENV.items():
        if value is None:
            os.environ.pop(name, None)
        else:
            os.environ[name] = value


def key_event(key):
    return pygame.event.Event(pygame.KEYDOWN, key=key)


def quit_event():
    return pygame.event.Event(pygame.QUIT)


class AppTestCase(unittest.TestCase):
    """Базовый класс: у каждого теста свой временный results.json."""

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.results_path = Path(self.tmp_dir.name) / "results.json"
        self.app = GameApp("Alex", "normal", results_path=self.results_path)

    def tearDown(self):
        self.tmp_dir.cleanup()

    def started_app(self, difficulty="normal"):
        """Новое приложение с начатой партией.

        start_game() вызывается ровно один раз из состояния menu, как
        требует контракт, а не посреди партии.
        """
        app = GameApp("Alex", difficulty, results_path=self.results_path)
        app.start_game()
        return app

    def saved(self):
        return storage.load_results(self.results_path)


class InitAndStartTest(AppTestCase):
    def test_init_does_not_open_window_or_read_files(self):
        self.assertEqual(self.app.state, "menu")
        self.assertEqual(self.app.best_score, 0)
        self.assertFalse(self.results_path.exists())

    def test_start_game_allowed_states(self):
        for state in ("menu", "game_over", "victory"):
            with self.subTest(state=state):
                self.app.state = state
                self.app.handle_event(key_event(pygame.K_RETURN))
                self.assertEqual(self.app.state, "playing")
                self.assertEqual(self.app.model.status, "running")

    def test_enter_ignored_while_playing_and_paused(self):
        app = self.started_app()
        for state in ("playing", "paused"):
            with self.subTest(state=state):
                app.state = state
                with patch.object(app.model, "reset") as reset:
                    app.handle_event(key_event(pygame.K_RETURN))
                reset.assert_not_called()
                self.assertEqual(app.state, state)

    # Дефект D-1 (game/application.py): start_game() не проверяет состояние,
    # хотя контракт разрешает новую партию только из menu/game_over/victory.
    # Убрать декоратор после исправления: иначе будет "unexpected success".
    @unittest.expectedFailure
    def test_start_game_ignored_while_playing_or_paused(self):
        app = self.started_app()
        for state in ("playing", "paused"):
            app.state = state
            with patch.object(app.model, "reset") as reset:
                app.start_game()
            reset.assert_not_called()
            self.assertEqual(app.state, state)

    def test_start_game_reads_best_score(self):
        for score in (10, 50, 30):
            storage.save_result(
                {"player": "Bob", "timestamp": "2026-12-04T13:00:00+03:00",
                 "difficulty": "easy", "score": score, "outcome": "lost"},
                self.results_path,
            )
        self.app.start_game()
        self.assertEqual(self.app.best_score, 50)


class KeysAndStatesTest(AppTestCase):
    def test_direction_keys_mapping(self):
        mapping = {
            pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
            pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
            pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
            pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
        }
        self.app.start_game()
        for key, direction in mapping.items():
            with self.subTest(key=pygame.key.name(key)):
                with patch.object(self.app.model, "change_direction") as change:
                    self.app.handle_event(key_event(key))
                change.assert_called_once_with(direction)

    def test_direction_keys_ignored_outside_playing(self):
        for state in ("menu", "paused", "game_over", "victory"):
            with self.subTest(state=state):
                self.app.state = state
                with patch.object(self.app.model, "change_direction") as change:
                    self.app.handle_event(key_event(pygame.K_UP))
                change.assert_not_called()

    def test_escape_pauses_and_resumes(self):
        self.app.start_game()
        self.assertTrue(self.app.handle_event(key_event(pygame.K_ESCAPE)))
        self.assertEqual(self.app.state, "paused")
        self.assertTrue(self.app.handle_event(key_event(pygame.K_ESCAPE)))
        self.assertEqual(self.app.state, "playing")

    def test_escape_exits_from_menu_and_end_screens(self):
        for state in ("menu", "game_over", "victory"):
            with self.subTest(state=state):
                self.app.state = state
                self.assertFalse(self.app.handle_event(key_event(pygame.K_ESCAPE)))

    def test_other_events_keep_running(self):
        self.assertTrue(self.app.handle_event(pygame.event.Event(pygame.MOUSEMOTION)))


class UpdateTimingTest(AppTestCase):
    def test_update_negative_dt_raises(self):
        app = self.started_app()
        with self.assertRaises(ValueError):
            app.update(-0.1)

    def test_dt_below_equal_and_above_interval(self):
        interval = 1 / 8
        cases = [(interval / 2, 0), (interval, 1), (interval * 2 + 0.001, 2)]
        for dt, expected_steps in cases:
            with self.subTest(dt=dt):
                app = self.started_app()
                with patch.object(app.model, "step", return_value="running") as step:
                    app.update(dt)
                self.assertEqual(step.call_count, expected_steps)

    def test_steps_per_second_depend_on_difficulty(self):
        for difficulty, steps in (("easy", 5), ("normal", 8), ("hard", 12)):
            with self.subTest(difficulty=difficulty):
                app = self.started_app(difficulty)
                with patch.object(app.model, "step", return_value="running") as step:
                    app.update(1.0 + 1e-6)
                self.assertEqual(step.call_count, steps)

    def test_no_steps_while_paused(self):
        app = self.started_app()
        app.state = "paused"
        with patch.object(app.model, "step") as step:
            app.update(10.0)
        step.assert_not_called()

    def test_pause_does_not_accumulate_time(self):
        app = self.started_app()
        with patch.object(app.model, "step", return_value="running") as step:
            app.update(0.1)
            app.handle_event(key_event(pygame.K_ESCAPE))
            app.update(5.0)
            app.handle_event(key_event(pygame.K_ESCAPE))
            app.update(0.05)
        step.assert_not_called()


class SavingTest(AppTestCase):
    def test_lost_saves_exactly_once(self):
        app = self.started_app()
        with patch.object(app.model, "step", return_value="lost"):
            app.update(1.0)
            app.update(1.0)
            app.update(1.0)
        self.assertEqual(app.state, "game_over")
        records = self.saved()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["outcome"], "lost")
        self.assertEqual(records[0]["player"], "Alex")
        self.assertEqual(records[0]["difficulty"], "normal")

    def test_won_saves_and_switches_to_victory(self):
        app = self.started_app()
        with patch.object(app.model, "step", return_value="won"):
            app.update(1.0)
        self.assertEqual(app.state, "victory")
        self.assertEqual(self.saved()[0]["outcome"], "won")

    def test_quit_while_playing_and_paused_saves_quit(self):
        for state in ("playing", "paused"):
            with self.subTest(state=state):
                app = self.started_app()
                app.state = state
                self.assertFalse(app.handle_event(quit_event()))
        outcomes = [r["outcome"] for r in self.saved()]
        self.assertEqual(outcomes, ["quit", "quit"])

    def test_q_in_paused_quits_and_saves(self):
        app = self.started_app()
        app.handle_event(key_event(pygame.K_ESCAPE))
        self.assertFalse(app.handle_event(key_event(pygame.K_q)))
        self.assertEqual(self.saved()[0]["outcome"], "quit")

    def test_quit_from_menu_does_not_save(self):
        self.assertFalse(self.app.handle_event(quit_event()))
        self.assertFalse(self.results_path.exists())

    def test_best_score_updates_after_successful_save(self):
        app = self.started_app()
        with patch("game.application.GameModel.score", new_callable=PropertyMock, return_value=70):
            with patch.object(app.model, "step", return_value="lost"):
                app.update(1.0)
        self.assertEqual(app.best_score, 70)

    def test_save_error_is_shown_and_not_repeated(self):
        app = self.started_app()
        with patch("game.application.save_result", side_effect=OSError("disk")) as save:
            with patch.object(app.model, "step", return_value="lost"):
                app.update(1.0)
                app.update(1.0)
        self.assertEqual(save.call_count, 1)
        self.assertTrue(app.message.startswith("Ошибка сохранения"))
        self.assertEqual(app.state, "game_over")

    def test_read_error_is_shown_and_corrupted_file_kept(self):
        self.results_path.write_text("{broken", encoding="utf-8")
        app = self.started_app()
        self.assertTrue(app.message.startswith("Ошибка чтения"))
        with patch.object(app.model, "step", return_value="lost"):
            app.update(1.0)
        self.assertTrue(app.message.startswith("Ошибка сохранения"))
        self.assertEqual(self.results_path.read_text(encoding="utf-8"), "{broken")


class IntegrationTest(AppTestCase):
    def test_real_model_hits_wall_and_saves_record(self):
        app = self.started_app()
        app.update(10.0)
        self.assertEqual(app.state, "game_over")
        records = self.saved()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["outcome"], "lost")
        self.assertEqual(records[0]["score"], app.model.score)

    def test_run_smoke_quit_from_menu(self):
        with patch("pygame.event.get", return_value=[quit_event()]):
            with patch.object(pygame, "quit", wraps=pygame.quit) as quit_mock:
                self.app.run()
        quit_mock.assert_called_once()
        self.assertFalse(self.results_path.exists())


if __name__ == "__main__":
    unittest.main()
