"""Unit-тесты для game.mechanics.GameModel.

Патч game.mechanics.Food.spawn предполагает, что GameModel вызывает
food.spawn(...) изнутри step(). Это разумное предположение по
контракту (еда появляется заново после поедания), но имя импорта
и точка вызова должны быть сверены с реальным game/mechanics.py,
когда он появится у участника 1.
"""
import unittest
from unittest.mock import patch

from game.mechanics import GameModel


class GameModelInitTest(unittest.TestCase):
    def test_init_invalid_size_raises(self):
        with self.assertRaises(ValueError):
            GameModel(cols=5, rows=20)
        with self.assertRaises(ValueError):
            GameModel(cols=30, rows=3)

    def test_reset_initial_state(self):
        model = GameModel(cols=30, rows=20)
        self.assertEqual(model.status, "running")
        self.assertEqual(model.score, 0)
        self.assertEqual(model.snake.head, (15, 10))


class GameModelStepTest(unittest.TestCase):
    def setUp(self):
        self.model = GameModel(cols=10, rows=10)

    @patch("game.mechanics.Food.spawn", return_value=None)
    def test_step_moves_without_food(self, _mock_spawn):
        head_before = self.model.snake.head
        self.model.step()
        dx, dy = self.model.snake.direction
        expected_head = (head_before[0] + dx, head_before[1] + dy)
        self.assertEqual(self.model.snake.head, expected_head)
        self.assertEqual(self.model.score, 0)

    def test_step_eats_food_grows_and_scores(self):
        head = self.model.snake.head
        dx, dy = self.model.snake.direction
        food_cell = (head[0] + dx, head[1] + dy)
        with patch("game.mechanics.Food.spawn", return_value=food_cell):
            self.model.food.spawn(self.model.cols, self.model.rows, self.model.snake.body)
        length_before = len(self.model.snake)
        self.model.step()
        self.assertEqual(self.model.score, 10)
        self.assertEqual(len(self.model.snake), length_before + 1)

    def test_step_boundary_collision(self):
        directions_and_targets = [
            ((1, 0), "right wall"),
            ((-1, 0), "left wall"),
            ((0, 1), "bottom wall"),
            ((0, -1), "top wall"),
        ]
        for direction, label in directions_and_targets:
            with self.subTest(label=label):
                model = GameModel(cols=10, rows=10)
                model.change_direction(direction)
                status = "running"
                for _ in range(40):
                    status = model.step()
                    if status != "running":
                        break
                self.assertEqual(status, "lost")

    def test_step_self_collision(self):
        with patch("game.mechanics.Food.spawn", return_value=None):
            self.model.change_direction((0, 1))
            self.model.step()
            self.model.change_direction((-1, 0))
            self.model.step()
            self.model.change_direction((0, -1))
            status = self.model.step()
            self.assertEqual(status, "lost")

    def test_step_frozen_after_terminal_status(self):
        with patch("game.mechanics.Food.spawn", return_value=None):
            while self.model.status == "running":
                self.model.step()
            body_before = self.model.snake.body
            score_before = self.model.score
            self.model.step()
            self.assertEqual(self.model.snake.body, body_before)
            self.assertEqual(self.model.score, score_before)

    def test_change_direction_ignored_when_not_running(self):
        with patch("game.mechanics.Food.spawn", return_value=None):
            while self.model.status == "running":
                self.model.step()
            accepted = self.model.change_direction((0, 1))
            self.assertFalse(accepted)

    def test_step_allows_entering_vacated_tail(self):
        # Маленькое поле, движение по кольцу: без роста голова на
        # следующем шаге входит в клетку, которую хвост только что
        # освободил. Статус должен остаться running.
        model = GameModel(cols=10, rows=10)
        with patch("game.mechanics.Food.spawn", return_value=None):
            for direction in [(0, 1), (-1, 0), (0, -1), (1, 0)]:
                model.change_direction(direction)
                status = model.step()
        self.assertEqual(status, "running")

    @unittest.skip(
        "Нужен реальный game/mechanics.py: без него нельзя безопасно "
        "довести змейку до полного заполнения минимального поля 6x4 "
        "без риска написать тест под выдуманную, а не настоящую логику."
    )
    def test_step_win_condition(self):
        # Доработать после появления game/mechanics.py: довести
        # змейку реальными шагами до заполнения всего поля 6x4 и
        # проверить model.status == 'won'.
        pass


if __name__ == "__main__":
    unittest.main()
