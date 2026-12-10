"""Unit-тесты для game.food.Food."""
import unittest
from unittest.mock import patch

from game.food import Food


class FoodTest(unittest.TestCase):
    def test_initial_position_is_none(self):
        food = Food()
        self.assertIsNone(food.position)

    @patch("game.food.random.choice")
    def test_spawn_returns_free_cell(self, mock_choice):
        food = Food()
        mock_choice.return_value = (2, 2)
        result = food.spawn(cols=3, rows=3, occupied=((0, 0), (1, 1)))
        self.assertEqual(result, (2, 2))
        self.assertEqual(food.position, (2, 2))

    @patch("game.food.random.choice")
    def test_spawn_excludes_occupied_cells(self, mock_choice):
        food = Food()
        occupied = ((0, 0), (1, 0), (0, 1))

        def fake_choice(candidates):
            self.assertNotIn((0, 0), candidates)
            self.assertNotIn((1, 0), candidates)
            self.assertNotIn((0, 1), candidates)
            return candidates[0]

        mock_choice.side_effect = fake_choice
        food.spawn(cols=2, rows=2, occupied=occupied)

    def test_spawn_single_free_cell(self):
        food = Food()
        occupied = tuple((x, y) for x in range(2) for y in range(2) if (x, y) != (1, 1))
        result = food.spawn(cols=2, rows=2, occupied=occupied)
        self.assertEqual(result, (1, 1))

    def test_spawn_full_field_returns_none(self):
        food = Food()
        occupied = tuple((x, y) for x in range(2) for y in range(2))
        result = food.spawn(cols=2, rows=2, occupied=occupied)
        self.assertIsNone(result)
        self.assertIsNone(food.position)

    def test_spawn_invalid_size_raises(self):
        food = Food()
        with self.assertRaises(ValueError):
            food.spawn(cols=0, rows=5, occupied=())
        with self.assertRaises(ValueError):
            food.spawn(cols=5, rows=-1, occupied=())


if __name__ == "__main__":
    unittest.main()
