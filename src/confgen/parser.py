"""Синтаксический разбор учебного конфигурационного языка (lark)."""

from functools import cache
from pathlib import Path

from lark import Lark
from lark.exceptions import (
    UnexpectedCharacters,
    UnexpectedEOF,
    UnexpectedInput,
    UnexpectedToken,
)

from .errors import ConfigSyntaxError

GRAMMAR_FILE = Path(__file__).with_name("grammar.lark")
END_TOKEN = "$END"


@cache
def build_parser():
    """Создаёт LALR-разборщик по файлу грамматики."""
    grammar = GRAMMAR_FILE.read_text(encoding="utf-8")
    return Lark(grammar, parser="lalr", maybe_placeholders=False)


def describe_token_error(exc):
    """Возвращает описание ошибки для неожиданного токена."""
    if exc.token.type == END_TOKEN:
        return "неожиданный конец файла"
    return f"неожиданный токен {str(exc.token)!r}"


def describe_error(exc):
    """Формирует понятное сообщение о синтаксической ошибке."""
    if isinstance(exc, UnexpectedEOF):
        return "синтаксическая ошибка: неожиданный конец файла"
    place = f"строка {exc.line}, столбец {exc.column}"
    if isinstance(exc, UnexpectedCharacters):
        what = f"недопустимый символ {exc.char!r}"
    elif isinstance(exc, UnexpectedToken):
        what = describe_token_error(exc)
    else:
        what = "неожиданный ввод"
    return f"синтаксическая ошибка ({place}): {what}"


def parse(text):
    """Строит дерево разбора или бросает ConfigSyntaxError."""
    try:
        return build_parser().parse(text)
    except UnexpectedInput as exc:
        raise ConfigSyntaxError(describe_error(exc)) from exc
