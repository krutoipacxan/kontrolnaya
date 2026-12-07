"""Тесты всех конструкций учебного конфигурационного языка."""

import tomllib
import unittest

from confgen.cli import translate
from confgen.errors import ConfigError, ConfigSyntaxError


def convert(text):
    """Транслирует текст и разбирает результат через tomllib."""
    return tomllib.loads(translate(text))


class NumberTests(unittest.TestCase):
    """Числа."""

    def test_signed_and_unsigned(self):
        """Поддерживаются числа без знака, с плюсом и минусом."""
        data = convert("([ a : 5, b : -7, c : +3, d : 0 ])")
        self.assertEqual(data, {"a": 5, "b": -7, "c": 3, "d": 0})


class StringTests(unittest.TestCase):
    """Строки."""

    def test_simple_and_empty(self):
        """Обычная и пустая строки."""
        data = convert('([ a : "hello world", b : "" ])')
        self.assertEqual(data, {"a": "hello world", "b": ""})

    def test_unicode(self):
        """Строки с кириллицей."""
        self.assertEqual(convert('([ a : "Привет" ])'), {"a": "Привет"})

    def test_special_symbols_are_not_syntax(self):
        """Скобки и доллары внутри строки не считаются синтаксисом."""
        data = convert('([ a : "{ not comment } $x$ #(" ])')
        self.assertEqual(data, {"a": "{ not comment } $x$ #("})

    def test_multiline_string(self):
        """Строка может занимать несколько строк."""
        data = convert('([ a : "one\ntwo" ])')
        self.assertEqual(data, {"a": "one\ntwo"})


class ArrayTests(unittest.TestCase):
    """Массивы."""

    def test_empty(self):
        """Пустой массив."""
        self.assertEqual(convert("([ a : #( ) ])"), {"a": []})

    def test_numbers_separated_by_spaces(self):
        """Элементы разделяются пробелами."""
        self.assertEqual(convert("([ a : #( 1 -2 +3 ) ])"), {"a": [1, -2, 3]})

    def test_nested(self):
        """Массивы могут быть вложенными."""
        data = convert("([ a : #( #( 1 2 ) #( ) #( #( 3 ) ) ) ])")
        self.assertEqual(data, {"a": [[1, 2], [], [[3]]]})

    def test_mixed_values(self):
        """В массиве могут быть числа, строки, массивы и словари."""
        data = convert('([ a : #( 1 "x" #( 2 ) ([ k : 3 ]) ) ])')
        self.assertEqual(data, {"a": [1, "x", [2], {"k": 3}]})


class DictionaryTests(unittest.TestCase):
    """Словари."""

    def test_empty_root(self):
        """Пустой корневой словарь."""
        self.assertEqual(convert("([ ])"), {})

    def test_underscore_names(self):
        """Имена могут содержать подчёркивание."""
        data = convert("([ _a : 1, b_c : 2, __ : 3 ])")
        self.assertEqual(data, {"_a": 1, "b_c": 2, "__": 3})

    def test_trailing_comma(self):
        """После последней пары допускается запятая."""
        self.assertEqual(convert("([ a : 1, b : 2, ])"), {"a": 1, "b": 2})

    def test_nested(self):
        """Словари могут быть вложенными."""
        data = convert("([ a : ([ b : ([ c : 1 ]), d : ([ ]) ]) ])")
        self.assertEqual(data, {"a": {"b": {"c": 1}, "d": {}}})

    def test_inside_array(self):
        """Словари внутри массива."""
        data = convert("([ a : #( ([ x : 1 ]) ([ x : 2 ]) ) ])")
        self.assertEqual(data, {"a": [{"x": 1}, {"x": 2}]})

    def test_duplicate_key(self):
        """Повторяющийся ключ — ошибка."""
        with self.assertRaises(ConfigError):
            translate("([ a : 1, a : 2 ])")


class CommentTests(unittest.TestCase):
    """Многострочные комментарии."""

    def test_multiline(self):
        """Комментарий из нескольких строк игнорируется."""
        text = "{ первая\nвторая строка }\n([ a : 1 ])"
        self.assertEqual(convert(text), {"a": 1})

    def test_inside_structures(self):
        """Комментарии внутри словарей и массивов."""
        text = "([ a : { x } #( 1 { y } 2 ), { z } b : 3 ])"
        self.assertEqual(convert(text), {"a": [1, 2], "b": 3})

    def test_without_spaces(self):
        """Комментарий без пробелов вокруг."""
        data = convert("([ a : 1{c}, b : 2 ]){end}")
        self.assertEqual(data, {"a": 1, "b": 2})

    def test_between_definitions(self):
        """Комментарий между объявлениями констант."""
        text = "{a} def x := 1; {b} def y := 2; {c} ([ s : $x$, t : $y$ ])"
        self.assertEqual(convert(text), {"s": 1, "t": 2})


class ConstantTests(unittest.TestCase):
    """Объявление и вычисление констант."""

    def test_number_constant(self):
        """Числовая константа."""
        self.assertEqual(convert("def n := -4; ([ a : $n$ ])"), {"a": -4})

    def test_string_constant(self):
        """Строковая константа."""
        text = 'def s := "text"; ([ a : $s$ ])'
        self.assertEqual(convert(text), {"a": "text"})

    def test_array_constant(self):
        """Константа-массив."""
        text = "def arr := #( 1 2 ); ([ a : $arr$ ])"
        self.assertEqual(convert(text), {"a": [1, 2]})

    def test_dictionary_constant(self):
        """Константа-словарь."""
        text = "def d := ([ k : 1 ]); ([ a : $d$ ])"
        self.assertEqual(convert(text), {"a": {"k": 1}})

    def test_constant_uses_constant(self):
        """Константа может использовать ранее объявленную."""
        text = "def a := 1; def b := #( $a$ $a$ ); ([ r : $b$ ])"
        self.assertEqual(convert(text), {"r": [1, 1]})

    def test_reference_in_nested_places(self):
        """Вычисление констант во вложенных конструкциях."""
        text = "def v := 7; ([ a : #( ([ b : $v$ ]) #( $v$ ) ) ])"
        self.assertEqual(convert(text), {"a": [{"b": 7}, [7]]})

    def test_keyword_prefix_in_name(self):
        """Имя может начинаться с def."""
        text = "def define := 1; def d := 2; ([ a : $define$, b : $d$ ])"
        self.assertEqual(convert(text), {"a": 1, "b": 2})

    def test_copies_are_independent(self):
        """Повторное использование константы даёт независимые копии."""
        text = "def a := #( 1 ); ([ x : $a$, y : $a$ ])"
        self.assertEqual(convert(text), {"x": [1], "y": [1]})

    def test_undefined_constant(self):
        """Использование необъявленной константы — ошибка."""
        with self.assertRaisesRegex(ConfigError, "не объявлена"):
            translate("([ a : $missing$ ])")

    def test_use_before_definition(self):
        """Использование константы до объявления — ошибка."""
        with self.assertRaises(ConfigError):
            translate("def a := $b$; def b := 1; ([ ])")

    def test_redefinition(self):
        """Повторное объявление константы — ошибка."""
        with self.assertRaisesRegex(ConfigError, "уже объявлена"):
            translate("def a := 1; def a := 2; ([ ])")


class SyntaxErrorTests(unittest.TestCase):
    """Выявление синтаксических ошибок."""

    def assert_syntax_error(self, text):
        """Проверяет, что текст вызывает ConfigSyntaxError."""
        with self.assertRaises(ConfigSyntaxError):
            translate(text)

    def test_missing_semicolon(self):
        """Нет точки с запятой после объявления."""
        self.assert_syntax_error("def a := 1 ([ ])")

    def test_unknown_character(self):
        """Недопустимый символ."""
        self.assert_syntax_error("([ a : @ ])")

    def test_uppercase_name(self):
        """Имя с заглавными буквами недопустимо."""
        self.assert_syntax_error("([ Abc : 1 ])")

    def test_digit_in_name(self):
        """Цифры в именах недопустимы."""
        self.assert_syntax_error("([ a1 : 1 ])")

    def test_unclosed_dictionary(self):
        """Словарь не закрыт."""
        self.assert_syntax_error("([ a : 1 ")

    def test_unclosed_array(self):
        """Массив не закрыт."""
        self.assert_syntax_error("([ a : #( 1 2 ])")

    def test_unclosed_comment(self):
        """Комментарий не закрыт."""
        self.assert_syntax_error("{ comment ([ a : 1 ])")

    def test_unterminated_string(self):
        """Строка не закрыта."""
        self.assert_syntax_error('([ a : "abc ])')

    def test_missing_colon(self):
        """Нет двоеточия в паре словаря."""
        self.assert_syntax_error("([ a 1 ])")

    def test_missing_comma(self):
        """Нет запятой между парами."""
        self.assert_syntax_error("([ a : 1 b : 2 ])")

    def test_missing_root_dictionary(self):
        """Нет корневого словаря."""
        self.assert_syntax_error("def a := 1;")

    def test_float_is_not_number(self):
        """Дробные числа не входят в язык."""
        self.assert_syntax_error("([ a : 1.5 ])")

    def test_message_has_position(self):
        """Сообщение содержит номер строки."""
        with self.assertRaisesRegex(ConfigSyntaxError, "строка 2"):
            translate("([ a : 1,\n b : @ ])")

    def test_unclosed_dictionary_message(self):
        """Сообщение о неожиданном конце файла."""
        with self.assertRaisesRegex(ConfigSyntaxError, "конец файла"):
            translate("([ a : 1 ")


if __name__ == "__main__":
    unittest.main()
