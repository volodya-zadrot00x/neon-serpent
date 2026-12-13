
"""Управляющая логика игры NEON SERPENT."""

import sys
from datetime import datetime

import pygame

from .config import WIDTH, HEIGHT, FPS, SPEEDS
from .mechanics import GameModel
from .storage import (
    DEFAULT_RESULTS_PATH,
    get_best_score,
    load_results,
    save_result,
)


class GameApp:
    """Управляет состоянием игры, событиями и игровым циклом."""

    def __init__(
        self,
        player: str,
        difficulty: str,
        results_path=DEFAULT_RESULTS_PATH,
    ) -> None:
        """Создаёт управляющий объект игры."""
        self.player = player
        self.difficulty = difficulty
        self.results_path = results_path

        self.model = GameModel()
        self.state = "menu"
        self.best_score = 0
        self.message = ""

        self._time_accumulator = 0.0
        self._result_saved = False
        self._skip_next_update = False

    def start_game(self) -> None:
        """Начинает новую партию."""
        self.model.reset()
        self._time_accumulator = 0.0
        self._result_saved = False
        self._skip_next_update = True
        self.message = ""

        try:
            results = load_results(self.results_path)
            self.best_score = get_best_score(results)
        except (ValueError, OSError) as exc:
            self.message = f"Ошибка чтения результатов: {exc}"

        self.state = "playing"

    def _finish_game(self, outcome: str) -> None:
        """Завершает партию и сохраняет её результат."""
        if self._result_saved:
            return

        self._result_saved = True

        result = {
            "player": self.player,
            "timestamp": datetime.now().astimezone().isoformat(
                timespec="seconds"
            ),
            "difficulty": self.difficulty,
            "score": self.model.score,
            "outcome": outcome,
        }

        try:
            save_result(result, self.results_path)
            self.best_score = max(self.best_score, self.model.score)
            self.message = "Результат сохранён."
        except (ValueError, OSError) as exc:
            self.message = f"Ошибка сохранения результата: {exc}"

    def handle_event(self, event) -> bool:
        """Обрабатывает события клавиатуры и закрытия окна."""
        if event.type == pygame.QUIT:
            if self.state in ("playing", "paused"):
                self._finish_game("quit")

                if self.message.startswith("Ошибка"):
                    print(self.message, file=sys.stderr)

            return False

        if event.type != pygame.KEYDOWN:
            return True

        # Начало новой игры или перезапуск.
        if event.key == pygame.K_RETURN:
            if self.state in ("menu", "game_over", "victory"):
                self.start_game()
            return True

        # Пауза и продолжение игры.
        if event.key == pygame.K_ESCAPE:
            if self.state == "playing":
                self.state = "paused"
                self._time_accumulator = 0.0
            elif self.state == "paused":
                self.state = "playing"
                self._time_accumulator = 0.0
                self._skip_next_update = True
            else:
                return False

            return True

        # Выход из игры во время паузы.
        if event.key == pygame.K_q and self.state == "paused":
            self._finish_game("quit")
            return False

        # Управление змейкой.
        if self.state == "playing":
            directions = {
                pygame.K_UP: (0, -1),
                pygame.K_w: (0, -1),
                pygame.K_DOWN: (0, 1),
                pygame.K_s: (0, 1),
                pygame.K_LEFT: (-1, 0),
                pygame.K_a: (-1, 0),
                pygame.K_RIGHT: (1, 0),
                pygame.K_d: (1, 0),
            }

            if event.key in directions:
                self.model.change_direction(directions[event.key])

        return True

    def update(self, dt: float) -> None:
        """Обновляет игровую модель с учётом прошедшего времени."""
        if dt < 0:
            raise ValueError("Время не может быть отрицательным.")

        if self.state != "playing":
            return

        self._time_accumulator += dt

        # Интервал между перемещениями змейки.
        interval = 1 / SPEEDS[self.difficulty]

        # Выполняем игровые шаги, пока накопленного времени достаточно.
        while (
            self._time_accumulator >= interval
            and self.state == "playing"
        ):
            self._time_accumulator -= interval

            status = self.model.step()

            if status == "lost":
                self._finish_game("lost")
                self.state = "game_over"

            elif status == "won":
                self._finish_game("won")
                self.state = "victory"

    def run(self) -> None:
        """Запускает основной игровой цикл."""
        from .interface import Renderer

        pygame.init()

        try:
            screen = pygame.display.set_mode((WIDTH, HEIGHT))
            pygame.display.set_caption("NEON SERPENT")

            renderer = Renderer(screen)
            clock = pygame.time.Clock()

            running = True

            while running:
                # Обрабатываем события до обновления модели.
                for event in pygame.event.get():
                    if not self.handle_event(event):
                        running = False
                        break

                if not running:
                    break

                # Получаем время между кадрами в секундах.
                dt = clock.tick(FPS) / 1000.0

                # Не учитываем время, прошедшее до старта или продолжения.
                if self._skip_next_update:
                    self._skip_next_update = False
                else:
                    self.update(dt)

                # Отрисовка текущего состояния игры.
                renderer.draw(
                    self.model,
                    self.state,
                    self.player,
                    self.difficulty,
                    self.best_score,
                    self.message,
                )

                pygame.display.flip()

        finally:
            pygame.quit()
