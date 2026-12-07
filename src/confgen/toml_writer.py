"""Сериализация данных в формат TOML."""

import json

DEL_CHAR = "\x7f"
DEL_ESCAPE = "\\u007f"


def format_string(value):
    """Возвращает строку TOML в двойных кавычках."""
    text = json.dumps(value, ensure_ascii=False)
    return text.replace(DEL_CHAR, DEL_ESCAPE)


def format_inline_table(table):
    """Возвращает inline-таблицу TOML."""
    if not table:
        return "{}"
    pairs = (f"{key} = {format_value(item)}" for key, item in table.items())
    return "{ " + ", ".join(pairs) + " }"


def format_value(value):
    """Возвращает inline-представление значения TOML."""
    if isinstance(value, dict):
        return format_inline_table(value)
    if isinstance(value, list):
        return "[" + ", ".join(format_value(item) for item in value) + "]"
    if isinstance(value, str):
        return format_string(value)
    return str(value)


def emit_table(table, path, lines):
    """Дописывает в lines содержимое таблицы и вложенных таблиц."""
    for key, value in table.items():
        if not isinstance(value, dict):
            lines.append(f"{key} = {format_value(value)}")
    for key, value in table.items():
        if isinstance(value, dict):
            child = path + [key]
            if lines:
                lines.append("")
            lines.append("[" + ".".join(child) + "]")
            emit_table(value, child, lines)


def dump_toml(data):
    """Преобразует словарь в текст TOML."""
    lines = []
    emit_table(data, [], lines)
    return "".join(f"{line}\n" for line in lines)
