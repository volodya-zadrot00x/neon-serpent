# NEON SERPENT

NEON SERPENT — классическая игра «Змейка» в неоновом стиле, разработанная на языке Python с использованием библиотеки Pygame.

Проект выполнен в рамках учебной дисциплины «Языки программирования».

## Возможности игры

- Управление змейкой с клавиатуры.
- Случайная генерация еды.
- Увеличение длины змейки.
- Проверка столкновений.
- Подсчёт очков.
- Три уровня сложности.
- Главное меню.
- Пауза и продолжение игры.
- Экраны победы и поражения.
- Сохранение результатов в JSON.

## Используемые технологии

- Python 3.10+
- Pygame
- ООП
- Git и GitHub
- argparse
- JSON
- unittest
- Sphinx

## Установка

Клонирование репозитория:

```bash
git clone https://github.com/volodya-zadrot00x/neon-serpent.git
cd neon-serpent
```

Создание виртуального окружения:

```bash
python -m venv .venv
```

Активация в Git Bash (Windows):

```bash
source .venv/Scripts/activate
```

Установка зависимостей:

```bash
python -m pip install -r requirements.txt
```

## Запуск игры

Стандартный запуск:

```bash
python main.py
```

Запуск с дополнительными параметрами:

```bash
python main.py --player Alex --difficulty hard
```

Аргументы командной строки:

| Аргумент | Назначение |
|---|---|
| --player | Имя игрока |
| --difficulty | Уровень сложности |

## Управление

| Клавиша | Действие |
|---|---|
| WASD / Стрелки | Движение змейки |
| Enter | Начало новой игры |
| Esc | Пауза / Продолжение / Выход из меню |
| Q | Выход из игры во время паузы |

## Уровни сложности

| Уровень | Скорость (клеток/с) |
|---|---:|
| easy | 5 |
| normal | 8 |
| hard | 12 |

За каждую съеденную единицу еды начисляется 10 очков.

## Структура проекта

```text
neon-serpent/
├── main.py
├── README.md
├── requirements.txt
├── .gitignore
├── game/
│   ├── __init__.py
│   ├── config.py
│   ├── snake.py
│   ├── food.py
│   ├── mechanics.py
│   ├── application.py
│   ├── storage.py
│   └── interface.py
├── tests/
├── docs/
└── results/
```

## Участники проекта

| Участник | Обязанности |
|---|---|
| infallibl3 | Игровая механика |
| volodya-zadrot00x | Управляющая логика, запуск игры, JSON |
| memxolive-cmd | Графический интерфейс |
| 2LIME2 | Тестирование и документация |

## Сохранение результатов

Результаты игровых сессий сохраняются в файле:

`results/results.json`

## Запуск тестов

Автоматизированные тесты реализованы с использованием unittest.

```bash
python -m unittest discover -v
```

## Документация

Документация проекта создаётся с использованием Sphinx.

Для генерации HTML-документации необходимо выполнить:

```bash
python -m sphinx -b html docs docs/_build/html
```

После сборки открыть файл:

`docs/_build/html/index.html`
