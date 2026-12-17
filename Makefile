# Te same polecenia uruchamia lokalnie programista, GitHub Actions i Jenkins.
VENV ?= .venv
PY   := $(VENV)/bin/python

.PHONY: venv lint test build docker clean

venv:
	python3 -m venv $(VENV)
	$(PY) -m pip install -q --upgrade pip
	$(PY) -m pip install -q -e . -r requirements-dev.txt

lint:
	$(VENV)/bin/ruff check .
	$(VENV)/bin/ruff format --check .

test:
	$(VENV)/bin/pytest --cov --cov-report=term-missing --cov-fail-under=90 \
		--junitxml=reports/junit.xml

build:
	$(PY) -m pip wheel -q --no-deps -w dist .

docker:
	docker build -t logstat:dev .
	docker run --rm -v $(PWD)/sample:/data:ro logstat:dev /data/auth.log -t 3 || true

clean:
	rm -rf $(VENV) dist reports .pytest_cache .coverage *.egg-info src/*.egg-info
