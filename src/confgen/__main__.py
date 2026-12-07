"""Запуск: python -m confgen -i input.conf -o output.toml"""

import sys

from .cli import main

sys.exit(main())
