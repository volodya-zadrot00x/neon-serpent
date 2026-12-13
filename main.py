
"""Точка входа в игру NEON SERPENT."""

import argparse

from game.application import GameApp
from game.config import SPEEDS


def parse_args(argv=None):
    """Разбирает аргументы командной строки.

    Args:
        argv: Список аргументов. Если None, используются аргументы
            командной строки.

    Returns:
        Namespace с именем игрока и уровнем сложности.
    """
    parser = argparse.ArgumentParser(
        description="NEON SERPENT — игра Змейка."
    )

    parser.add_argument(
        "--player",
        default="Player",
        help="Имя игрока (по умолчанию: Player).",
    )

    parser.add_argument(
        "--difficulty",
        choices=SPEEDS.keys(),
        default="normal",
        help="Уровень сложности: easy, normal или hard.",
    )

    args = parser.parse_args(argv)

    args.player = args.player.strip()

    if not args.player:
        parser.error("Имя игрока не может быть пустым.")

    return args


def main():
    """Запускает игру."""
    args = parse_args()

    game = GameApp(
        player=args.player,
        difficulty=args.difficulty,
    )

    game.run()


if __name__ == "__main__":
    main()
