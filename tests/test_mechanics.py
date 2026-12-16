"""Unit-тесты для game.mechanics.GameModel.

Еда в тестах не случайна: модель создаётся с патчем game.food.random.choice,
поэтому стартовая еда всегда в углу (0, 0), вдали от пути змейки. Так тесты
идемпотентны и не зависят от генератора случайных чисел.
"""
import unittest
from unittest.mock import patch

from game.mechanics import GameModel

COLS = ROWS = 10
FOOD_CORNER = (0, 0)


def make_model(cols=COLS, rows=ROWS):
    """Создаёт модель, у которой стартовая еда стоит в углу (0, 0)."""
    with patch("game.food.random.choice", return_value=FOOD_CORNER):
        return GameModel(cols=cols, rows=rows)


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
        self.assertEqual(model.snake.body, ((15, 10), (14, 10), (13, 10)))

    def test_reset_starts_new_game_after_loss(self):
        model = make_model()
        while model.step() == "running":
            pass
        self.assertEqual(model.status, "lost")
        model.reset()
        self.assertEqual(model.status, "running")
        self.assertEqual(model.score, 0)
        self.assertEqual(len(model.snake), 3)


class GameModelStepTest(unittest.TestCase):
    def setUp(self):
        self.model = make_model()

    def test_step_moves_without_food(self):
        head_x, head_y = self.model.snake.head
        status = self.model.step()
        self.assertEqual(status, "running")
        self.assertEqual(self.model.snake.head, (head_x + 1, head_y))
        self.assertEqual(len(self.model.snake), 3)
        self.assertEqual(self.model.score, 0)

    def test_step_eats_food_grows_and_scores(self):
        head_x, head_y = self.model.snake.head
        food_cell = (head_x + 1, head_y)
        # Патчим random.choice, а не Food.spawn: так настоящий код spawn()
        # сам выставляет позицию еды (Mock вместо метода её не меняет).
        with patch("game.food.random.choice", return_value=food_cell):
            self.model.food.spawn(
                self.model.cols, self.model.rows, self.model.snake.body
            )
        length_before = len(self.model.snake)
        self.model.step()
        self.assertEqual(self.model.score, 10)
        self.assertEqual(len(self.model.snake), length_before + 1)
        self.assertNotIn(self.model.food.position, self.model.snake.body)

    def test_step_boundary_collision(self):
        # Поле 10x10, старт (5, 5), движение вправо. Для левой стены
        # сначала нужен поворот вниз: разворот на 180 градусов запрещён.
        # (название, повороты, ось координаты головы, её значение у стены)
        cases = [
            ("правая стена", [], 0, COLS - 1),
            ("левая стена", [(0, 1), (-1, 0)], 0, 0),
            ("нижняя стена", [(0, 1)], 1, ROWS - 1),
            ("верхняя стена", [(0, -1)], 1, 0),
        ]
        for label, turns, axis, wall in cases:
            with self.subTest(label=label):
                model = make_model()
                for direction in turns[:-1]:
                    model.change_direction(direction)
                    model.step()
                if turns:
                    model.change_direction(turns[-1])
                status = "running"
                for _ in range(40):
                    status = model.step()
                    if status != "running":
                        break
                self.assertEqual(status, "lost")
                self.assertEqual(model.snake.head[axis], wall)

    def test_step_self_collision(self):
        # Тело длиной 3 физически не может столкнуться с собой: хвост
        # освобождает клетку раньше, чем голова до неё дойдёт. Растим
        # змейку до длины 7 (еда на каждом шаге через патч random.choice),
        # затем манёвр вниз-влево-вверх приводит голову в клетку тела.
        with patch(
            "game.food.random.choice",
            side_effect=lambda candidates: self.model.snake.next_head(),
        ):
            for _ in range(4):
                self.model.food.spawn(
                    self.model.cols, self.model.rows, self.model.snake.body
                )
                self.model.step()
        self.assertEqual(len(self.model.snake), 7)

        for direction in ((0, 1), (-1, 0), (0, -1)):
            self.model.change_direction(direction)
            status = self.model.step()
        self.assertEqual(status, "lost")

    def test_step_allows_entering_vacated_tail(self):
        # Съедаем одну еду (длина 4), затем идём по квадрату 2x2:
        # вниз, влево, вверх. На последнем шаге голова входит ровно в
        # клетку хвоста, которую хвост освобождает на этом же шаге.
        with patch("game.food.random.choice", side_effect=[(6, 5), (0, 0)]):
            self.model.food.spawn(
                self.model.cols, self.model.rows, self.model.snake.body
            )
            self.model.step()
        self.assertEqual(len(self.model.snake), 4)

        for direction in ((0, 1), (-1, 0)):
            self.model.change_direction(direction)
            self.model.step()
        self.model.change_direction((0, -1))
        self.assertEqual(self.model.snake.next_head(), self.model.snake.body[-1])
        status = self.model.step()
        self.assertEqual(status, "running")
        self.assertEqual(self.model.snake.head, (5, 5))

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

    def test_step_frozen_after_terminal_status(self):
        while self.model.step() == "running":
            pass
        body_before = self.model.snake.body
        score_before = self.model.score
        self.assertEqual(self.model.step(), "lost")
        self.assertEqual(self.model.snake.body, body_before)
        self.assertEqual(self.model.score, score_before)

    def test_change_direction_ignored_when_not_running(self):
        while self.model.step() == "running":
            pass
        direction_before = self.model.snake.direction
        self.assertFalse(self.model.change_direction((0, 1)))
        self.assertEqual(self.model.snake.direction, direction_before)


if __name__ == "__main__":
    unittest.main()
