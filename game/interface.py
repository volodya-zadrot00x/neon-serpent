import pygame

# Импортируем константы из общего конфига проекта
from game.config import (
    WIDTH, HEIGHT, COLS, ROWS, CELL_SIZE, 
    FIELD_X, FIELD_Y, POINTS_PER_FOOD
)

class Renderer:
    """Класс для отрисовки всех визуальных элементов игры."""

    # --- Палитра цветов (RGB-кортежи) ---
    COLOR_BG = (11, 21, 30)         # #0B151E
    COLOR_GRID = (27, 48, 58)       # #1B303A
    COLOR_SNAKE = (85, 239, 190)    # #55EFBE (бирюзовый)
    COLOR_HEAD = (175, 255, 206)    # #AFFfCE (светлая голова)
    COLOR_FOOD = (255, 85, 125)     # #FF557D (розовая еда)
    COLOR_TEXT = (225, 237, 240)    # #E1EDF0 (светлый текст)
    COLOR_TEXT_DIM = (146, 168, 183)# #92A8B7 (приглушённый)
    COLOR_OVERLAY = (11, 21, 30, 200) # Полупрозрачный фон для паузы/меню

    def __init__(self, screen: pygame.Surface) -> None:

        self.screen = screen
        
        # Инициализация шрифтов
        # Используем pygame.font.Font(None, size), чтобы не зависеть от внешних файлов
        self.font_title = pygame.font.Font(None, 64)
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 24)

    def draw(
        self, 
        model, 
        state: str, 
        player: str, 
        difficulty: str, 
        best_score: int, 
        message: str = ''
    ) -> None:
        """Главный метод отрисовки
        Args:
            model: Экземпляр GameModel (содержит змейку, еду, счет).
            state: Текущее состояние приложения ('menu', 'playing', 'paused', etc).
            player: Имя игрока.
            difficulty: Уровень сложности ('easy', 'normal', 'hard').
            best_score: Рекордный счет.
            message: Сообщение об ошибке (по умолчанию пустое).
        """
        # 1. Очистка экрана (заливка фоном)
        self.screen.fill(self.COLOR_BG)
        
        # Если мы не в меню, рисуем игровое поле, змейку и еду
        if state in ('playing', 'paused', 'game_over', 'victory'):
            self._draw_grid()
            self._draw_snake(model.snake.body)
            self._draw_food(model.food.position)
            self._draw_hud(player, difficulty, model.score, best_score)
        
        # Отрисовка экранов поверхностей (меню, пауза, конец игры)
        if state != 'playing':
            self._draw_overlay(state, model.score, best_score, message)

    def _cell_to_pixels(self, x: int, y: int) -> tuple[int, int]:
        """Преобразует координаты клетки в пиксели экрана
        
        Args:
            x: Координата клетки по горизонтали.
            y: Координата клетки по вертикали.
            
        Returns:
            Кортеж (px, py) — пиксельные координаты левого верхнего угла клетки.
        """
        px = FIELD_X + x * CELL_SIZE
        py = FIELD_Y + y * CELL_SIZE
        return px, py

    def _draw_grid(self) -> None:
        """Рисуем сетку игрового поля"""
        # Рисуем вертикальные линии
        for col in range(COLS + 1):
            x = FIELD_X + col * CELL_SIZE
            pygame.draw.line(
                self.screen, self.COLOR_GRID, 
                (x, FIELD_Y), 
                (x, FIELD_Y + ROWS * CELL_SIZE)
            )
        # Рисуем горизонтальные линии
        for row in range(ROWS + 1):
            y = FIELD_Y + row * CELL_SIZE
            pygame.draw.line(
                self.screen, self.COLOR_GRID, 
                (FIELD_X, y), 
                (FIELD_X + COLS * CELL_SIZE, y)
            )

    def _draw_snake(self, body: tuple[tuple[int, int], ...]) -> None:
        """Рисуем змейку
        
        Args:
            body: Кортеж координат клеток змейки от головы к хвосту.
        """
        for i, (x, y) in enumerate(body):
            px, py = self._cell_to_pixels(x, y)
            # Создаем прямоугольник с небольшим отступом (1-2 px) для красоты
            rect = pygame.Rect(px + 1, py + 1, CELL_SIZE - 2, CELL_SIZE - 2)
            
            if i == 0:
                # Голова светлее
                pygame.draw.rect(self.screen, self.COLOR_HEAD, rect, border_radius=4)
            else:
                # Тело бирюзовое
                pygame.draw.rect(self.screen, self.COLOR_SNAKE, rect, border_radius=4)

    def _draw_food(self, position: tuple[int, int] | None) -> None:
        """Рисует еду, если она есть на поле
        
        Args:
            position: Координаты еды (x, y) или None, если еды нет.
        """
        if position is None:
            return  # По ТЗ: если еды нет, ничего не рисуем
            
        x, y = position
        px, py = self._cell_to_pixels(x, y)
        center = (px + CELL_SIZE // 2, py + CELL_SIZE // 2)
        
        # Рисуем еду в виде круга
        pygame.draw.circle(
            self.screen, self.COLOR_FOOD, center, CELL_SIZE // 2 - 2
        )

    def _draw_text(
        self, 
        text: str, 
        font: pygame.font.Font, 
        color: tuple[int, int, int], 
        x: int, 
        y: int, 
        align: str = 'topleft'
    ) -> None:
        """Вспомогательный метод для рендера и вывода текста.
        
        Args:
            text: Строка текста.
            font: Шрифт для отрисовки.
            color: Цвет текста (RGB).
            x: Координата X.
            y: Координата Y.
            align: Выравнивание ('topleft', 'center', 'topright').
        """
        surface = font.render(text, True, color)
        rect = surface.get_rect()
        
        # Устанавливаем позицию в зависимости от выравнивания
        if align == 'topleft':
            rect.topleft = (x, y)
        elif align == 'center':
            rect.center = (x, y)
        elif align == 'topright':
            rect.topright = (x, y)
            
        self.screen.blit(surface, rect)

    def _draw_hud(
        self, 
        player: str, 
        difficulty: str, 
        score: int, 
        best_score: int
    ) -> None:
        """Рисует верхнюю и нижнюю информационные панели
        
        Args:
            player: Имя игрока.
            difficulty: Сложность.
            score: Текущие очки.
            best_score: Рекорд.
        """
        # Верхняя панель (0 - 72)
        self._draw_text("NEON SERPENT", self.font_large, self.COLOR_HEAD, 40, 20, 'topleft')
        
        # Имя и сложность (справа)
        info_text = f"Player: {player} | Diff: {difficulty.upper()}"
        self._draw_text(info_text, self.font_medium, self.COLOR_TEXT, WIDTH - 40, 30, 'topright')
        
        # Счет и рекорд (по центру сверху)
        score_text = f"Score: {score}"
        best_text = f"Best: {best_score}"
        self._draw_text(score_text, self.font_medium, self.COLOR_TEXT, WIDTH // 2, 25, 'center')
        self._draw_text(best_text, self.font_small, self.COLOR_TEXT_DIM, WIDTH // 2, 55, 'center')

        # Нижняя панель (552 - 600)
        # Управление
        controls = "Arrows / WASD to move | Esc to pause"
        self._draw_text(controls, self.font_small, self.COLOR_TEXT_DIM, WIDTH // 2, 570, 'center')

    def _draw_overlay(
        self, 
        state: str, 
        score: int, 
        best_score: int, 
        message: str = ''
    ) -> None:
        """Рисует полупрозрачный оверлей для меню и экранов состояний
        
        Args:
            state: Текущее состояние ('menu', 'paused', 'game_over', 'victory').
            score: Текущий счет.
            best_score: Рекорд.
            message: Сообщение (например, об ошибке).
        """
        # Создаем полупрозрачную поверхность на весь экран
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill(self.COLOR_OVERLAY)
        self.screen.blit(overlay, (0, 0))

        center_x = WIDTH // 2
        
        if state == 'menu':
            self._draw_text("NEON SERPENT", self.font_title, self.COLOR_HEAD, center_x, 200, 'center')
            self._draw_text("Press ENTER to start", self.font_medium, self.COLOR_TEXT, center_x, 300, 'center')
            self._draw_text("Press ESC to exit", self.font_medium, self.COLOR_TEXT_DIM, center_x, 350, 'center')
            
        elif state == 'paused':
            self._draw_text("PAUSED", self.font_large, self.COLOR_HEAD, center_x, 250, 'center')
            self._draw_text("Press ESC to resume", self.font_medium, self.COLOR_TEXT, center_x, 320, 'center')
            self._draw_text("Press Q to quit", self.font_medium, self.COLOR_TEXT_DIM, center_x, 370, 'center')
            
        elif state == 'game_over':
            self._draw_text("GAME OVER", self.font_large, self.COLOR_FOOD, center_x, 250, 'center')
            self._draw_text(f"Score: {score}  |  Best: {best_score}", self.font_medium, self.COLOR_TEXT, center_x, 320, 'center')
            self._draw_text("Press ENTER to retry", self.font_small, self.COLOR_TEXT, center_x, 380, 'center')
            self._draw_text("Press ESC to exit", self.font_small, self.COLOR_TEXT_DIM, center_x, 420, 'center')
            
        elif state == 'victory':
            self._draw_text("VICTORY!", self.font_large, self.COLOR_SNAKE, center_x, 250, 'center')
            self._draw_text(f"Score: {score}  |  Best: {best_score}", self.font_medium, self.COLOR_TEXT, center_x, 320, 'center')
            self._draw_text("Press ENTER to play again", self.font_small, self.COLOR_TEXT, center_x, 380, 'center')
            self._draw_text("Press ESC to exit", self.font_small, self.COLOR_TEXT_DIM, center_x, 420, 'center')

        # Отрисовка сообщения об ошибке (если есть)
        if message:
            # Выделяем цветом, размещаем так, чтобы не перекрывать подсказки
            self._draw_text(message, self.font_small, (255, 100, 100), center_x, 480, 'center')