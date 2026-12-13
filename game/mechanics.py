"""Правила игры без графического интерфейса и таймера."""

from .config import COLS, POINTS_PER_FOOD, ROWS
from .food import Food
from .snake import Snake


class GameModel:
    """Управляет змейкой, едой, очками и состоянием партии."""

    def __init__(self, cols: int = COLS, rows: int = ROWS) -> None:
        """Создаёт игровую модель.

        Args:
            cols: Количество столбцов.
            rows: Количество строк.

        Raises:
            ValueError: Поле меньше 6 на 4 клетки.
        """
        if cols < 6 or rows < 4:
            raise ValueError("Минимальный размер поля — 6 на 4 клетки.")
        self._cols = cols
        self._rows = rows
        self.reset()

    @property
    def cols(self) -> int:
        """Возвращает количество столбцов."""
        return self._cols

    @property
    def rows(self) -> int:
        """Возвращает количество строк."""
        return self._rows

    @property
    def snake(self) -> Snake:
        """Возвращает объект змейки."""
        return self._snake

    @property
    def food(self) -> Food:
        """Возвращает объект еды."""
        return self._food

    @property
    def score(self) -> int:
        """Возвращает текущий счёт."""
        return self._score

    @property
    def status(self) -> str:
        """Возвращает состояние running, lost или won."""
        return self._status

    def reset(self) -> None:
        """Начинает новую партию с начальным телом и нулём очков."""
        x, y = self._cols // 2, self._rows // 2
        self._snake = Snake([(x, y), (x - 1, y), (x - 2, y)])
        self._food = Food()
        self._score = 0
        self._status = "running"
        self._food.spawn(self._cols, self._rows, self._snake.body)

    def change_direction(self, direction: tuple[int, int]) -> bool:
        """Передаёт запрос поворота змейке во время активной партии.

        Args:
            direction: Запрашиваемое направление.

        Returns:
            True, если поворот принят, иначе False.

        Raises:
            ValueError: Недопустимое направление в активной партии.
        """
        if self._status != "running":
            return False
        return self._snake.change_direction(direction)

    def step(self) -> str:
        """Выполняет один игровой шаг и проверяет его последствия.

        Returns:
            Текущее состояние партии: running, lost или won.
        """
        if self._status != "running":
            return self._status

        next_head = self._snake.next_head()
        x, y = next_head
        grow = next_head == self._food.position
        body = self._snake.body
        occupied = body if grow else body[:-1]

        if not (0 <= x < self._cols and 0 <= y < self._rows):
            self._status = "lost"
            return self._status
        if next_head in occupied:
            self._status = "lost"
            return self._status

        self._snake.move(grow)
        if grow:
            self._score += POINTS_PER_FOOD
            position = self._food.spawn(
                self._cols, self._rows, self._snake.body
            )
            if position is None:
                self._status = "won"
        return self._status
