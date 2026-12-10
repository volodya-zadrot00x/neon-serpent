# Матрица требований → тесты (NEON SERPENT, участник 4)

Коммит "test plan/fixtures". Составлена по общему контракту проекта
(API-описания game.snake, game.food, game.mechanics, game.storage,
main, game.application, game.interface) до появления реальных файлов
от участников 1–3.

## game.snake.Snake

| № | Требование | Тест | Проверка |
|---|---|---|---|
| 1 | Конструктор копирует входное тело | test_init_copies_body | assertEqual + мутация исходного списка не влияет на snake |
| 2 | body/head/direction — свойства только для чтения | test_properties_reflect_state | assertEqual |
| 3 | __len__ возвращает длину тела | test_len | assertEqual |
| 4 | next_head() не меняет тело | test_next_head_does_not_mutate | assertEqual(body до/после) |
| 5 | Обычный шаг: голова+1, хвост-1 | test_move_normal_step | assertEqual |
| 6 | move(grow=True) увеличивает длину на 1 | test_move_with_growth | assertEqual(len) |
| 7 | Принятый поворот меняет direction сразу | test_change_direction_accepts_valid_turn | assertTrue + assertEqual |
| 8 | Запрет разворота на 180° | test_change_direction_rejects_opposite | assertFalse |
| 9 | Запрет того же направления | test_change_direction_rejects_same_direction | assertFalse |
| 10 | Запрет второго поворота за один шаг | test_change_direction_rejects_second_turn | assertFalse |
| 11 | Блокировка поворота сбрасывается после move() | test_turn_lock_resets_after_move | assertTrue |
| 12 | Пустое тело → ValueError | test_init_empty_body_raises | assertRaises(ValueError) |
| 13 | Неединичное/диагональное направление → ValueError | test_change_direction_invalid_raises | assertRaises(ValueError) |

## game.food.Food

| № | Требование | Тест | Проверка |
|---|---|---|---|
| 1 | position изначально None | test_initial_position_is_none | assertIsNone |
| 2 | spawn выбирает свободную клетку через random.choice | test_spawn_returns_free_cell | patch('game.food.random.choice'), assertEqual |
| 3 | Еда не появляется на теле | test_spawn_excludes_occupied_cells | assertNotIn(position, occupied) |
| 4 | Единственная свободная клетка возвращается без патча | test_spawn_single_free_cell | assertEqual |
| 5 | Заполненное поле → None | test_spawn_full_field_returns_none | assertIsNone |
| 6 | Неверный размер → ValueError | test_spawn_invalid_size_raises | assertRaises(ValueError) |

## game.mechanics.GameModel

| № | Требование | Тест | Проверка |
|---|---|---|---|
| 1 | Размер меньше 6x4 → ValueError | test_init_invalid_size_raises | assertRaises(ValueError) |
| 2 | reset(): голова (cols//2, rows//2), score=0, status='running' | test_reset_initial_state | assertEqual |
| 3 | Обычный шаг без еды | test_step_moves_without_food | assertEqual(body) |
| 4 | Еда: +10 очков, +1 сегмент | test_step_eats_food_grows_and_scores | assertEqual(score), assertEqual(len) |
| 5 | Столкновение с каждой границей поля | test_step_boundary_collision | subTest по 4 направлениям, assertEqual(status, 'lost') |
| 6 | Самостолкновение | test_step_self_collision | assertEqual(status, 'lost') |
| 7 | Вход в освобождаемый хвост разрешён | test_step_allows_entering_vacated_tail | assertEqual(status, 'running') |
| 8 | Заполнение поля → победа | test_step_win_condition | assertEqual(status, 'won') |
| 9 | После lost/won step() ничего не меняет | test_step_frozen_after_terminal_status | assertEqual(body/score до и после) |
| 10 | change_direction игнорируется не в running | test_change_direction_ignored_when_not_running | assertFalse |

## game.storage

| № | Требование | Тест | Проверка |
|---|---|---|---|
| 1 | Нет файла → [] | test_load_missing_file_returns_empty_list | assertEqual([]) |
| 2 | Запись/чтение UTF-8 | test_save_and_load_round_trip_utf8 | assertEqual |
| 3 | Несколько записей без потерь | test_save_multiple_results_not_lost | assertEqual(len==3) |
| 4 | get_best_score: максимум / 0 на пустом | test_get_best_score_max_and_empty | assertEqual |
| 5 | Создание каталога | test_save_creates_directory | assertTrue(path.exists()) |
| 6 | Повреждённый JSON → ValueError | test_load_corrupted_json_raises | assertRaises(ValueError) |
| 7 | Неверная схема → ValueError | test_load_wrong_schema_raises | assertRaises(ValueError) |
| 8 | Повреждённый файл не затирается | test_save_does_not_overwrite_corrupted_file | assertRaises + файл не изменён |
| 9 | Невалидные поля записи → ValueError (score/outcome/difficulty/date) | test_save_invalid_fields_raise | subTest, assertRaises(ValueError) |
| 10 | Ошибка доступа → OSError (через mock) | test_save_access_error_via_mock_oserror | patch(..., side_effect=OSError), assertRaises(OSError) |

## main

| № | Требование | Тест | Проверка |
|---|---|---|---|
| 1 | Значения по умолчанию (--player Player, --difficulty normal) | test_parse_args_defaults | assertEqual |
| 2 | Явные параметры | test_parse_args_custom_values | assertEqual |
| 3 | Пробелы в имени обрезаются | test_parse_args_strips_whitespace | assertEqual |
| 4 | Пустое имя → SystemExit(2) | test_parse_args_empty_name_raises | assertRaises(SystemExit), code==2 |
| 5 | Неизвестная сложность → SystemExit(2) | test_parse_args_unknown_difficulty_raises | assertRaises(SystemExit), code==2 |
| 6 | --help → SystemExit(0) | test_parse_args_help_exits_zero | assertRaises(SystemExit), code==0 |
| 7 | main() вызывает GameApp.run через mock | test_main_calls_gameapp_run | patch('main.GameApp'), assert_called_once |
| 8 | Импорт модуля не запускает игру | test_import_has_no_side_effects | импорт в setUp без исключений/запуска окна |

## game.application.GameApp (частично — ждём game/application.py)

| № | Требование | Тест | Проверка |
|---|---|---|---|
| 1 | Конструктор не открывает окно/не читает файлы, state='menu' | test_init_does_not_open_window_or_read_files | assertEqual(state,'menu') |
| 2 | start_game() только из menu/game_over/victory | test_start_game_allowed_states | subTest, assertEqual(model.status,'running') |
| 3 | update(dt<0) → ValueError | test_update_negative_dt_raises | assertRaises(ValueError) |
| 4 | Пауза не копит время | test_pause_does_not_accumulate_time | assertEqual(шаги отсутствуют) |
| 5 | Ровно одна запись в storage при переходе в терминальный статус | test_terminal_status_saves_exactly_once | call_count==1 (mock save_result) |
| 6 | quit при активной партии сохраняет результат | test_quit_during_active_game_saves | assert save_result вызван с outcome='quit' |
| 7 | quit из меню не сохраняет | test_quit_from_menu_does_not_save | save_result.assert_not_called() |
| 8 | Рекорд обновляется после успешной записи | test_best_score_updates_after_save | assertEqual |

**Заблокировано** до кода участника 3: конкретные имена внутренних
атрибутов GameApp, порядок создания Renderer внутри run(). Как
появится game/application.py — тесты уточняются, не раньше.

## game.interface.Renderer (заблокировано)

| № | Требование | Тест | Статус |
|---|---|---|---|
| 1 | draw() не меняет модель и не бросает исключений для всех state | test_draw_does_not_mutate_model_and_is_safe | можно писать по контракту сигнатур |
| 2 | draw() с food=None, длинным именем, сообщением | test_draw_edge_cases_do_not_raise | можно писать сейчас |
| 3 | Стабильные пиксели/геометрия по дизайну | — | **конфликт: нужен согласованный дизайн (цвета/отрисовка) от участника 3, иначе тест будет выдуман** |

Этот пункт — открытый вопрос к команде, не решаю его сам за участника 3.
