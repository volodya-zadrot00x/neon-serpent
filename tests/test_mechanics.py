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
        # Патчим random.choice (а не сам Food.spawn), чтобы реальный
        # код spawn() сам выставил self._position — иначе Mock просто
        # подменяет метод и не трогает внутреннее состояние объекта.
        with patch("game.food.random.choice", return_value=food_cell):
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
        # Тело длиной 3 физически не может столкнуться само с собой —
        # хвост всегда освобождает клетку раньше, чем голова до неё
        # дойдёт. Сначала растим змейку до длины 7 (еда на каждом
        # шаге через патч random.choice), затем делаем манёвр,
        # который гарантированно приводит голову в клетку тела.
        with patch(
            "game.food.random.choice",
            side_effect=lambda candidates: self.model.snake.next_head(),
        ):
            for _ in range(4):
                self.model.food.spawn(self.model.cols, self.model.rows, self.model.snake.body)
                self.model.step()
        self.assertEqual(len(self.model.snake), 7)

        with patch("game.mechanics.Food.spawn", return_value=None):
            for direction in ((0, 1), (-1, 0), (0, -1)):
                self.model.change_direction(direction)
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

    def test_step_win_condition(self):
        # Гамильтонов путь по полю 6x4 (найден перебором с учётом
        # стартового тела [(3,2),(2,2),(1,2)]): змейка проходит все
        # 24 клетки, съедая еду на каждом шаге, и заполняет поле.
        model = GameModel(cols=6, rows=4)
        directions = [
            (1, 0), (1, 0), (0, 1), (-1, 0), (-1, 0), (-1, 0), (-1, 0),
            (-1, 0), (0, -1), (0, -1), (1, 0), (1, 0), (1, 0), (1, 0),
            (1, 0), (0, -1), (-1, 0), (-1, 0), (-1, 0), (-1, 0), (-1, 0),
        ]
        status = "running"
        with patch(
            "game.food.random.choice",
            side_effect=lambda candidates: model.snake.next_head(),
        ):
            for direction in directions:
                model.change_direction(direction)
                model.food.spawn(model.cols, model.rows, model.snake.body)
                status = model.step()
        self.assertEqual(status, "won")
        self.assertEqual(len(model.snake), model.cols * model.rows)


if __name__ == "__main__":
    unittest.main()
