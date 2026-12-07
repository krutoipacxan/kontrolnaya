"""Тесты сериализатора TOML."""

import tomllib
import unittest

from confgen.toml_writer import dump_toml, format_value


class FormatValueTests(unittest.TestCase):
    """Форматирование отдельных значений."""

    def test_number(self):
        """Целое число."""
        self.assertEqual(format_value(-12), "-12")

    def test_string_escaping(self):
        """Экранирование спецсимволов в строке."""
        text = 'a"b\\c\nd\x7f'
        result = format_value(text)
        self.assertEqual(tomllib.loads(f"k = {result}"), {"k": text})

    def test_unicode_string(self):
        """Кириллица не экранируется."""
        self.assertEqual(format_value("щ"), '"щ"')

    def test_array(self):
        """Массив с вложенными значениями."""
        self.assertEqual(format_value([1, "a", [2]]), '[1, "a", [2]]')

    def test_inline_table(self):
        """Словарь внутри массива — inline-таблица."""
        self.assertEqual(format_value([{"a": 1}, {}]), "[{ a = 1 }, {}]")


class DumpTests(unittest.TestCase):
    """Формирование документа целиком."""

    def test_empty(self):
        """Пустой словарь даёт пустой документ."""
        self.assertEqual(dump_toml({}), "")

    def test_flat(self):
        """Плоский словарь."""
        self.assertEqual(dump_toml({"a": 1, "b": "x"}), 'a = 1\nb = "x"\n')

    def test_scalars_before_tables(self):
        """Простые ключи выводятся до таблиц."""
        data = {"t": {"x": 1}, "a": 2}
        self.assertEqual(dump_toml(data), "a = 2\n\n[t]\nx = 1\n")

    def test_nested_tables(self):
        """Вложенные таблицы получают составные заголовки."""
        data = {"a": {"b": {"c": 1}, "d": 2}}
        result = dump_toml(data)
        self.assertIn("[a.b]", result)
        self.assertEqual(tomllib.loads(result), data)

    def test_empty_nested_table(self):
        """Пустая вложенная таблица сохраняется."""
        data = {"a": {}}
        self.assertEqual(tomllib.loads(dump_toml(data)), data)


if __name__ == "__main__":
    unittest.main()
