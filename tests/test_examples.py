"""Тесты примеров конфигураций из каталога examples."""

import tomllib
import unittest
from pathlib import Path

from confgen.cli import translate

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"

SERVER = {
    "name": "billing-api",
    "port": 8080,
    "admin_ports": [9090, 9091],
    "limits": {"max_connections": 500, "timeout_seconds": 30},
    "upstreams": [
        {"host": "db1.local", "port": 5432},
        {"host": "db2.local", "port": 5432},
    ],
    "debug_offset": -5,
}

TEACHER = {"name": "Советов П.Н.", "chair": "КИС"}

SCHEDULE = {
    "group": "ИКБО-65-25",
    "semester": 3,
    "lessons": [
        {
            "subject": "Конфигурационное управление",
            "room": "A-101",
            "minutes": 90,
            "teacher": TEACHER,
        },
        {"subject": "Философия", "room": "Б-204", "minutes": 90},
    ],
    "breaks": [10, 20, 10],
}


def convert_example(name):
    """Транслирует пример и разбирает результат через tomllib."""
    text = (EXAMPLES / name).read_text(encoding="utf-8")
    return tomllib.loads(translate(text))


class ExampleTests(unittest.TestCase):
    """Примеры из разных предметных областей."""

    def test_server(self):
        """Пример: конфигурация веб-сервиса."""
        self.assertEqual(convert_example("server.conf"), SERVER)

    def test_schedule(self):
        """Пример: расписание учебной группы."""
        self.assertEqual(convert_example("schedule.conf"), SCHEDULE)


if __name__ == "__main__":
    unittest.main()
