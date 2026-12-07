"""Тесты интерфейса командной строки."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from confgen.cli import EXIT_ERROR, EXIT_OK, main


class CliTests(unittest.TestCase):
    """Запуск транслятора с файлами."""

    def setUp(self):
        """Создаёт временный каталог."""
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.input = Path(self.tmp.name) / "in.conf"
        self.output = Path(self.tmp.name) / "out.toml"

    def run_main(self, text):
        """Запускает main на тексте; возвращает код и stderr."""
        self.input.write_text(text, encoding="utf-8")
        err = io.StringIO()
        argv = ["-i", str(self.input), "-o", str(self.output)]
        with contextlib.redirect_stderr(err):
            code = main(argv)
        return code, err.getvalue()

    def test_success(self):
        """Успешная трансляция пишет TOML в файл."""
        code, _ = self.run_main("def a := 1; ([ x : $a$ ])")
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(self.output.read_text(encoding="utf-8"), "x = 1\n")

    def test_syntax_error(self):
        """При ошибке код EXIT_ERROR, файл не создаётся."""
        code, err = self.run_main("([ a : ")
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("Ошибка", err)
        self.assertFalse(self.output.exists())

    def test_semantic_error(self):
        """Ошибка вычисления константы."""
        code, err = self.run_main("([ a : $q$ ])")
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("не объявлена", err)

    def test_missing_input_file(self):
        """Отсутствующий входной файл."""
        err = io.StringIO()
        argv = ["-i", str(self.input), "-o", str(self.output)]
        with contextlib.redirect_stderr(err):
            code = main(argv)
        self.assertEqual(code, EXIT_ERROR)

    def test_missing_arguments(self):
        """Без обязательных ключей argparse завершает работу."""
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as ctx:
                main([])
        self.assertNotEqual(ctx.exception.code, EXIT_OK)


if __name__ == "__main__":
    unittest.main()
