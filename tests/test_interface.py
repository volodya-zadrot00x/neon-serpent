"""Тесты для game.interface.Renderer.

Работают на заглушке SDL (dummy-драйвер) без реального окна.
Геометрия считается из game.config, цвета берутся из Renderer.COLOR_*;
целые скриншоты не сравниваются, проверяются отдельные пиксели.
Визуальное качество (читаемость, вид) проверяется вручную.
"""
import os
import unittest
from unittest.mock import PropertyMock, patch

import pygame

from game.config import CELL_SIZE, FIELD_X, FIELD_Y, HEIGHT, WIDTH
from game.interface import Renderer
from game.mechanics import GameModel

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


def cell_center(x, y):
    return FIELD_X + x * CELL_SIZE + CELL_SIZE // 2, FIELD_Y + y * CELL_SIZE + CELL_SIZE // 2


class RendererTestCase(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.addCleanup(pygame.quit)
        self.screen = pygame.Surface((WIDTH, HEIGHT))
        self.renderer = Renderer(self.screen)
        self.model = GameModel()

    def draw(self, state="playing", **kwargs):
        params = dict(player="Alex", difficulty="normal", best_score=0)
        params.update(kwargs)
        self.renderer.draw(self.model, state, **params)

    def pixel(self, position):
        return tuple(self.screen.get_at(position))[:3]


class SafetyTest(RendererTestCase):
    def test_draw_does_not_mutate_model_for_all_states(self):
        body_before = self.model.snake.body
        food_before = self.model.food.position
        score_before = self.model.score
        for state in ("menu", "playing", "paused", "game_over", "victory"):
            with self.subTest(state=state):
                self.draw(state, best_score=100)
        self.assertEqual(self.model.snake.body, body_before)
        self.assertEqual(self.model.food.position, food_before)
        self.assertEqual(self.model.score, score_before)

    def test_draw_edge_cases_do_not_raise(self):
        self.draw("game_over", player="A" * 100, difficulty="hard",
                  message="Ошибка сохранения результата")

    def test_draw_without_food_does_not_raise(self):
        with patch("game.food.Food.position", new_callable=PropertyMock, return_value=None):
            self.draw("playing")


class MessageTest(RendererTestCase):
    def frame(self, state, message):
        self.draw(state, message=message)
        return pygame.image.tobytes(self.screen, "RGB")

    def test_message_is_visible_on_game_over(self):
        self.assertNotEqual(
            self.frame("game_over", ""),
            self.frame("game_over", "Ошибка сохранения результата"),
        )

    # Дефект D-3 (game/interface.py): сообщение рисуется только на экранах
    # поверх поля, а ошибка чтения результатов появляется уже в состоянии
    # playing и игроку не видна. Убрать декоратор после исправления.
    @unittest.expectedFailure
    def test_message_is_visible_while_playing(self):
        self.assertNotEqual(
            self.frame("playing", ""),
            self.frame("playing", "Ошибка чтения результатов"),
        )


class GeometryTest(RendererTestCase):
    def test_head_and_body_pixels(self):
        self.draw("playing")
        head_x, head_y = self.model.snake.head
        body_x, body_y = self.model.snake.body[1]
        self.assertEqual(self.pixel(cell_center(head_x, head_y)), Renderer.COLOR_HEAD)
        self.assertEqual(self.pixel(cell_center(body_x, body_y)), Renderer.COLOR_SNAKE)

    def test_food_pixel(self):
        with patch("game.food.random.choice", return_value=(0, 0)):
            self.model.food.spawn(self.model.cols, self.model.rows, self.model.snake.body)
        self.draw("playing")
        self.assertEqual(self.pixel(cell_center(0, 0)), Renderer.COLOR_FOOD)

    def test_no_food_pixel_when_food_is_none(self):
        with patch("game.food.Food.position", new_callable=PropertyMock, return_value=None):
            self.draw("playing")
        self.assertEqual(self.pixel(cell_center(0, 0)), Renderer.COLOR_BG)

    def test_menu_does_not_draw_field(self):
        self.draw("menu")
        head_x, head_y = self.model.snake.head
        self.assertNotEqual(self.pixel(cell_center(head_x, head_y)), Renderer.COLOR_HEAD)


if __name__ == "__main__":
    unittest.main()
