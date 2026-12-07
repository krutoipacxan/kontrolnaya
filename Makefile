PYTHON ?= python3
INPUT ?= examples/server.conf
OUTPUT ?= out/result.toml
export PYTHONPATH := src

.PHONY: install test run

install:
	$(PYTHON) -m pip install -r requirements.txt

test:
	$(PYTHON) -m unittest discover -s tests -v

run:
	mkdir -p $(dir $(OUTPUT))
	$(PYTHON) -m confgen -i $(INPUT) -o $(OUTPUT)
