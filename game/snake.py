"""Представление тела и движения змейки."""


class Snake:
    """Хранит тело змейки и управляет её перемещением."""

    def __init__(
        self,
        body: list[tuple[int, int]],
        direction: tuple[int, int] = (1, 0),
    ) -> None:
        """Создаёт змейку.

        Args:
            body: Координаты сегментов от головы до хвоста.
            direction: Начальное направление движения.

        Raises:
            ValueError: Тело пустое или направление недопустимо.
        """
        if not body:
            raise ValueError("Тело змейки не может быть пустым.")
        self._validate_direction(direction)
        self._body = body.copy()
        self._direction = direction
        self._turned = False

    @staticmethod
    def _validate_direction(direction: tuple[int, int]) -> None:
        """Проверяет допустимость направления движения."""
        if direction not in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            raise ValueError("Допустимы только четыре направления.")

    @property
    def body(self) -> tuple[tuple[int, int], ...]:
        """Возвращает неизменяемую последовательность сегментов."""
        return tuple(self._body)

    @property
    def head(self) -> tuple[int, int]:
        """Возвращает координаты головы."""
        return self._body[0]

    @property
    def direction(self) -> tuple[int, int]:
        """Возвращает текущее направление."""
        return self._direction

    def __len__(self) -> int:
        """Возвращает количество сегментов змейки."""
        return len(self._body)

    def change_direction(self, direction: tuple[int, int]) -> bool:
        """Пытается изменить направление один раз за шаг.

        Args:
            direction: Новое направление движения.

        Returns:
            True, если поворот принят, иначе False.

        Raises:
            ValueError: Направление недопустимо.
        """
        self._validate_direction(direction)
        dx, dy = self._direction
        if self._turned or direction in (self._direction, (-dx, -dy)):
            return False
        self._direction = direction
        self._turned = True
        return True

    def next_head(self) -> tuple[int, int]:
        """Вычисляет следующую координату головы без изменения тела."""
        x, y = self.head
        dx, dy = self._direction
        return x + dx, y + dy

    def move(self, grow: bool = False) -> None:
        """Перемещает змейку на одну клетку.

        Args:
            grow: Если True, хвост сохраняется и тело удлиняется.
        """
        self._body.insert(0, self.next_head())
        if not grow:
            self._body.pop()
        self._turned = False
