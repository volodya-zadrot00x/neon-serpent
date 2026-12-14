"""Unit-тесты для main.parse_args и main.main.

Импорт модуля main не должен открывать окно, запускать игру или
создавать файлы — это проверяется самим фактом, что импорт в начале
файла проходит без побочных эффектов.
"""
import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

import main


class ParseArgsTest(unittest.TestCase):
    def test_parse_args_defaults(self):
        args = main.parse_args([])
        self.assertEqual(args.player, "Player")
        self.assertEqual(args.difficulty, "normal")

    def test_parse_args_custom_values(self):
        args = main.parse_args(["--player", "Alex", "--difficulty", "hard"])
        self.assertEqual(args.player, "Alex")
        self.assertEqual(args.difficulty, "hard")

    def test_parse_args_strips_whitespace(self):
        args = main.parse_args(["--player", "  Alex  "])
        self.assertEqual(args.player, "Alex")

    def test_parse_args_empty_name_raises(self):
        with redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                main.parse_args(["--player", "   "])
        self.assertEqual(cm.exception.code, 2)

    def test_parse_args_unknown_difficulty_raises(self):
        with redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                main.parse_args(["--difficulty", "impossible"])
        self.assertEqual(cm.exception.code, 2)

    def test_parse_args_help_exits_zero(self):
        with redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                main.parse_args(["--help"])
        self.assertEqual(cm.exception.code, 0)


class MainEntryPointTest(unittest.TestCase):
    @patch("main.GameApp")
    def test_main_calls_gameapp_run(self, mock_game_app_class):
        with patch("sys.argv", ["main.py", "--player", "Alex", "--difficulty", "hard"]):
            main.main()
        mock_game_app_class.assert_called_once()
        mock_game_app_class.return_value.run.assert_called_once()


if __name__ == "__main__":
    unittest.main()
