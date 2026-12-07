"""Вычисление констант и построение значений конфигурации."""

import copy

from lark import Transformer
from lark.exceptions import VisitError

from .errors import ConfigError


class Evaluator(Transformer):
    """Превращает дерево разбора в значения Python.

    Объявления констант выполняются слева направо, поэтому
    константу можно использовать только после её объявления.
    """

    def __init__(self):
        """Создаёт вычислитель с пустой таблицей констант."""
        super().__init__()
        self.constants = {}

    def number(self, items):
        """Целое число."""
        return int(items[0])

    def string(self, items):
        """Строка без обрамляющих кавычек."""
        return str(items[0])[1:-1]

    def array(self, items):
        """Массив значений."""
        return list(items)

    def pair(self, items):
        """Пара «имя : значение» словаря."""
        return items[0], items[1]

    def dictionary(self, items):
        """Словарь; повторяющиеся ключи запрещены."""
        result = {}
        for key, value in items:
            if key in result:
                raise ConfigError(
                    f"строка {key.line}: повторяющийся ключ '{key}'"
                )
            result[str(key)] = value
        return result

    def def_stmt(self, items):
        """Объявление константы: def имя := значение;"""
        name, value = items
        if name in self.constants:
            raise ConfigError(
                f"строка {name.line}: константа '{name}' уже объявлена"
            )
        self.constants[str(name)] = value

    def const_ref(self, items):
        """Вычисление константы: $имя$"""
        name = items[0]
        if name not in self.constants:
            raise ConfigError(
                f"строка {name.line}: константа '{name}' не объявлена"
            )
        return copy.deepcopy(self.constants[name])

    def start(self, items):
        """Корневой словарь конфигурации."""
        return items[-1]


def evaluate(tree):
    """Вычисляет дерево разбора и возвращает корневой словарь."""
    try:
        return Evaluator().transform(tree)
    except VisitError as exc:
        if isinstance(exc.orig_exc, ConfigError):
            raise exc.orig_exc from None
        raise
