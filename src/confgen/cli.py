"""Интерфейс командной строки транслятора."""

import argparse
import sys
from pathlib import Path

from .errors import ConfigError
from .evaluator import evaluate
from .parser import parse
from .toml_writer import dump_toml

EXIT_OK = 0
EXIT_ERROR = 1


def build_arg_parser():
    """Создаёт разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="confgen",
        description="Транслятор учебного конфигурационного языка в TOML.",
    )
    parser.add_argument(
        "-i", "--input", required=True, help="путь к входному файлу"
    )
    parser.add_argument(
        "-o", "--output", required=True, help="путь к выходному TOML-файлу"
    )
    return parser


def translate(text):
    """Транслирует текст на учебном языке в текст TOML."""
    return dump_toml(evaluate(parse(text)))


def run(input_path, output_path):
    """Читает входной файл, транслирует и пишет результат."""
    text = Path(input_path).read_text(encoding="utf-8")
    result = translate(text)
    Path(output_path).write_text(result, encoding="utf-8")


def main(argv=None):
    """Точка входа; возвращает код завершения процесса."""
    args = build_arg_parser().parse_args(argv)
    try:
        run(args.input, args.output)
    except (ConfigError, OSError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_OK
