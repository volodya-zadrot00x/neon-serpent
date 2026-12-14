"""Unit-тесты для game.snake.Snake.

Проверяют создание, свойства, движение и правила поворота согласно
контракту проекта NEON SERPENT.
"""
import unittest

from game.snake import Snake


class SnakeInitTest(unittest.TestCase):
    """Создание змейки и read-only свойства."""

    def test_init_copies_body(self):
        source_body = [(5, 5), (4, 5), (3, 5)]
        snake = Snake(list(source_body))
        source_body.append((2, 5))
        self.assertEqual(snake.body, ((5, 5), (4, 5), (3, 5)))

    def test_properties_reflect_state(self):
        snake = Snake([(5, 5), (4, 5), (3, 5)], direction=(1, 0))
        self.assertEqual(snake.head, (5, 5))
        self.assertEqual(snake.direction, (1, 0))
        self.assertIsInstance(snake.body, tuple)

    def test_len(self):
        snake = Snake([(5, 5), (4, 5), (3, 5)])
        self.assertEqual(len(snake), 3)

    def test_init_empty_body_raises(self):
        with self.assertRaises(ValueError):
            Snake([])


class SnakeMovementTest(unittest.TestCase):
    """Поведение next_head() и move()."""

    def setUp(self):
        self.snake = Snake([(5, 5), (4, 5), (3, 5)], direction=(1, 0))

    def test_next_head_does_not_mutate(self):
        body_before = self.snake.body
        next_head = self.snake.next_head()
        self.assertEqual(next_head, (6, 5))
        self.assertEqual(self.snake.body, body_before)

    def test_move_normal_step(self):
        self.snake.move(grow=False)
        self.assertEqual(self.snake.body, ((6, 5), (5, 5), (4, 5)))

    def test_move_with_growth(self):
        self.snake.move(grow=True)
        self.assertEqual(len(self.snake), 4)
        self.assertEqual(self.snake.body, ((6, 5), (5, 5), (4, 5), (3, 5)))


class SnakeTurnRulesTest(unittest.TestCase):
    """Правила смены направления."""

    def setUp(self):
        self.snake = Snake([(5, 5), (4, 5), (3, 5)], direction=(1, 0))

    def test_change_direction_accepts_valid_turn(self):
        accepted = self.snake.change_direction((0, 1))
        self.assertTrue(accepted)
        self.assertEqual(self.snake.direction, (0, 1))

    def test_change_direction_rejects_opposite(self):
        accepted = self.snake.change_direction((-1, 0))
        self.assertFalse(accepted)
        self.assertEqual(self.snake.direction, (1, 0))

    def test_change_direction_rejects_same_direction(self):
        accepted = self.snake.change_direction((1, 0))
        self.assertFalse(accepted)

    def test_change_direction_rejects_second_turn_same_step(self):
        first = self.snake.change_direction((0, 1))
        second = self.snake.change_direction((-1, 0))
        self.assertTrue(first)
        self.assertFalse(second)
        self.assertEqual(self.snake.direction, (0, 1))

    def test_turn_lock_resets_after_move(self):
        self.snake.change_direction((0, 1))
        self.snake.move()
        accepted = self.snake.change_direction((1, 0))
        self.assertTrue(accepted)

    def test_change_direction_invalid_raises(self):
        with self.assertRaises(ValueError):
            self.snake.change_direction((1, 1))
        with self.assertRaises(ValueError):
            self.snake.change_direction((2, 0))


if __name__ == "__main__":
    unittest.main()
