
"""Сохранение и загрузка результатов игровых сессий."""

import json
import os
import tempfile
from datetime import datetime
from pathlib import Path

from .config import SPEEDS


# Путь к файлу с результатами относительно корня проекта.
DEFAULT_RESULTS_PATH = (
    Path(__file__).resolve().parent.parent
    / "results"
    / "results.json"
)


def _validate_result(result: dict) -> None:
    """Проверяет правильность одной записи результата.

    Args:
        result: Словарь с данными игровой сессии.

    Raises:
        ValueError: Если запись не соответствует схеме.
    """
    required_keys = {
        "player", "timestamp", "difficulty", "score", "outcome"
    }

    if not isinstance(result, dict) or set(result) != required_keys:
        raise ValueError("Неправильная структура записи результата.")

    if not isinstance(result["player"], str) or not result["player"].strip():
        raise ValueError("Имя игрока должно быть непустой строкой.")

    if not isinstance(result["timestamp"], str):
        raise ValueError("Дата должна быть строкой.")

    try:
        timestamp = datetime.fromisoformat(result["timestamp"])
    except ValueError as exc:
        raise ValueError("Неправильный формат даты.") from exc

    if timestamp.utcoffset() is None:
        raise ValueError("Дата должна содержать часовой пояс.")

    if result["difficulty"] not in SPEEDS:
        raise ValueError("Неизвестный уровень сложности.")

    if type(result["score"]) is not int or result["score"] < 0:
        raise ValueError("Счёт должен быть неотрицательным целым числом.")

    if result["outcome"] not in ("lost", "won", "quit"):
        raise ValueError("Неизвестный результат игры.")


def load_results(
    path: Path = DEFAULT_RESULTS_PATH,
) -> list[dict]:
    """Загружает результаты из JSON-файла.

    Args:
        path: Путь к файлу с результатами.

    Returns:
        Список игровых сессий. Если файла нет, возвращается [].

    Raises:
        ValueError: Если JSON повреждён или структура неправильная.
        OSError: Если возникла ошибка доступа к файлу.
    """
    try:
        with open(path, "r", encoding="utf-8") as file:
            results = json.load(file)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError as exc:
        raise ValueError("Файл результатов содержит повреждённый JSON.") from exc

    if not isinstance(results, list):
        raise ValueError("Файл результатов должен содержать список.")

    for result in results:
        _validate_result(result)

    return results


def save_result(
    result: dict,
    path: Path = DEFAULT_RESULTS_PATH,
) -> None:
    """Добавляет результат игры в JSON-файл.

    Args:
        result: Результат завершённой игровой сессии.
        path: Путь к файлу с результатами.

    Raises:
        ValueError: Если запись или существующий файл некорректны.
        OSError: Если возникла ошибка записи.
    """
    _validate_result(result)

    # Сначала загружаем и проверяем старые результаты.
    results = load_results(path)
    results.append(result)

    # Создаём папку, если её ещё нет.
    path.parent.mkdir(parents=True, exist_ok=True)

    # Записываем данные во временный файл рядом с основным.
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            suffix=".tmp",
            delete=False,
        ) as file:
            temp_path = Path(file.name)
            json.dump(
                results,
                file,
                ensure_ascii=False,
                indent=2,
            )
            file.write("\n")

        # Заменяем основной файл только после успешной записи.
        os.replace(temp_path, path)

    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def get_best_score(results: list[dict]) -> int:
    """Возвращает лучший счёт среди всех игровых сессий.

    Args:
        results: Список результатов.

    Returns:
        Максимальный счёт или 0, если список пустой.
    """
    return max(
        (result["score"] for result in results),
        default=0,
    )
