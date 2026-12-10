"""Тесты для game.interface.Renderer.

ЗАБЛОКИРОВАНО частично: проверка стабильных пикселей/геометрии
("Проверять отдельные стабильные пиксели/геометрию по согласованному
дизайну") требует согласованного с участником 3 дизайна (цвета,
точная раскладка элементов экрана). Этого согласования ещё не было —
см. test_matrix.md, раздел game.interface.Renderer. Ниже — только то,
что можно проверить по общему контракту API, без выдумывания дизайна.
"""
import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from game.interface import Renderer
from game.mechanics import GameModel


class RendererSafetyTest(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.screen = pygame.Surface((800, 600))
        self.renderer = Renderer(self.screen)
        self.model = GameModel(cols=30, rows=20)

    def tearDown(self):
        pygame.quit()

    def test_draw_does_not_mutate_model_and_is_safe_for_all_states(self):
        states = ("menu", "playing", "paused", "game_over", "victory")
        body_before = self.model.snake.body
        score_before = self.model.score
        for state in states:
            with self.subTest(state=state):
                self.renderer.draw(
                    self.model,
                    state=state,
                    player="Alex",
                    difficulty="normal",
                    best_score=100,
                )
        self.assertEqual(self.model.snake.body, body_before)
        self.assertEqual(self.model.score, score_before)

    def test_draw_edge_cases_do_not_raise(self):
        long_name = "A" * 100
        self.renderer.draw(
            self.model,
            state="game_over",
            player=long_name,
            difficulty="hard",
            best_score=0,
            message="Ошибка сохранения результата",
        )


if __name__ == "__main__":
    unittest.main()
