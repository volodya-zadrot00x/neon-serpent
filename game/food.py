"""Генерация еды на свободных клетках игрового поля."""

import random


class Food:
    """Хранит координаты еды и выбирает свободную клетку."""

    def __init__(self) -> None:
        """Создаёт еду без начальной позиции."""
        self._position: tuple[int, int] | None = None

    @property
    def position(self) -> tuple[int, int] | None:
        """Возвращает позицию еды или None."""
        return self._position

    def spawn(
        self,
        cols: int,
        rows: int,
        occupied: tuple[tuple[int, int], ...],
    ) -> tuple[int, int] | None:
        """Размещает еду на случайной свободной клетке.

        Args:
            cols: Количество столбцов.
            rows: Количество строк.
            occupied: Координаты занятых клеток.

        Returns:
            Координаты еды или None, если поле заполнено.

        Raises:
            ValueError: Размеры поля неположительные.
        """
        if cols <= 0 or rows <= 0:
            raise ValueError("Размеры поля должны быть положительными.")
        occupied_cells = set(occupied)
        free_cells = []
        for y in range(rows):
            for x in range(cols):
                if (x, y) not in occupied_cells:
                    free_cells.append((x, y))
        self._position = random.choice(free_cells) if free_cells else None
        return self._position
