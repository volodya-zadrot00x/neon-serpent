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

## game.application.GameApp (test_application.py, реальный код проверен)

| № | Требование | Тест | Проверка |
|---|---|---|---|
| 1 | Конструктор не открывает окно/не читает файлы, state='menu' | test_init_does_not_open_window_or_read_files | assertEqual, assertFalse(exists) |
| 2 | Enter запускает из menu/game_over/victory, игнорируется в playing/paused | test_start_game_allowed_states, test_enter_ignored_while_playing_and_paused | subTest, assert_not_called |
| 3 | Рекорд читается при старте | test_start_game_reads_best_score | assertEqual |
| 4 | Стрелки и WASD работают только в playing | test_direction_keys_mapping, test_direction_keys_ignored_outside_playing | assert_called_once_with / assert_not_called |
| 5 | Esc: пауза/продолжение; из меню и экранов окончания — выход | test_escape_pauses_and_resumes, test_escape_exits_from_menu_and_end_screens | assertEqual, assertFalse |
| 6 | update(dt<0) → ValueError | test_update_negative_dt_raises | assertRaises |
| 7 | dt меньше/равно/больше интервала; скорости easy/normal/hard | test_dt_below_equal_and_above_interval, test_steps_per_second_depend_on_difficulty | call_count |
| 8 | Пауза не копит время | test_no_steps_while_paused, test_pause_does_not_accumulate_time | assert_not_called |
| 9 | Ровно одна запись при lost/won | test_lost_saves_exactly_once, test_won_saves_and_switches_to_victory | assertEqual(len==1) |
| 10 | Закрытие окна/Q при активной партии пишет quit; из меню — нет | test_quit_while_playing_and_paused_saves_quit, test_q_in_paused_quits_and_saves, test_quit_from_menu_does_not_save | assertEqual, assertFalse(exists) |
| 11 | Рекорд обновляется после успешной записи | test_best_score_updates_after_successful_save | assertEqual |
| 12 | Ошибки чтения/записи показываются, повтор записи не идёт, файл не портится | test_save_error_is_shown_and_not_repeated, test_read_error_is_shown_and_corrupted_file_kept | call_count, assertEqual |
| 13 | Интеграция модель+приложение+storage; smoke run() с QUIT | test_real_model_hits_wall_and_saves_record, test_run_smoke_quit_from_menu | assertEqual, quit.assert_called_once |

## game.interface.Renderer (test_interface.py, реальный код проверен)

| № | Требование | Тест | Проверка |
|---|---|---|---|
| 1 | draw() не меняет модель для всех state | test_draw_does_not_mutate_model_for_all_states | assertEqual, subTest |
| 2 | Длинное имя, сообщение, еда None — без исключений | test_draw_edge_cases_do_not_raise, test_draw_without_food_does_not_raise | отсутствие исключений |
| 3 | Голова/тело/еда в нужных пикселях (геометрия из config) | test_head_and_body_pixels, test_food_pixel | assertEqual(pixel, COLOR_*) |
| 4 | Нет еды — нет пикселя еды; в меню поле не рисуется | test_no_food_pixel_when_food_is_none, test_menu_does_not_draw_field | assertEqual / assertNotEqual |

Визуальное качество проверяется вручную (см. docs/testing.rst).

## Дополнения после ревью (15.12.2026)

| № | Требование | Тест | Проверка |
|---|---|---|---|
| 1 | Стартовая еда детерминирована (идемпотентность) | make_model() в test_mechanics.py | patch('game.food.random.choice') |
| 2 | reset() после поражения возвращает начальное состояние | test_reset_starts_new_game_after_loss | assertEqual |
| 3 | Каждая из 4 стен: голова остановилась у нужной границы | test_step_boundary_collision | subTest, assertEqual(coord, wall) |
| 4 | Вход в освобождаемый хвост: цель шага == клетка хвоста | test_step_allows_entering_vacated_tail | assertEqual(next_head, body[-1]) |
| 5 | D-1: start_game() игнорируется во время партии | test_start_game_ignored_while_playing_or_paused | expectedFailure до исправления |
| 6 | D-2: нехешируемая difficulty -> ValueError | test_load_unhashable_difficulty_raises_value_error | expectedFailure до исправления |
| 7 | Сообщение видно на экране окончания | test_message_is_visible_on_game_over | assertNotEqual(кадры) |
| 8 | D-3: сообщение видно во время игры | test_message_is_visible_while_playing | expectedFailure до исправления |
