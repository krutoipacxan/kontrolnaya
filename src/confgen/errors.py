"""Классы исключений транслятора."""


class ConfigError(Exception):
    """Базовая ошибка трансляции конфигурации."""


class ConfigSyntaxError(ConfigError):
    """Синтаксическая ошибка во входном тексте."""
