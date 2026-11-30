POETRY ?= poetry
PORT ?= 8000
MANAGE := $(POETRY) run python manage.py
FIXTURE := catalog/fixtures/sample_catalog.json

.DEFAULT_GOAL := help
.PHONY: help setup setup-e2e init-env lock shell makemigrations migrate showmigrations createsuperuser run runserver test check verify load-fixture load-sample dump-fixture dump-sample e2e

help:
	@printf '%s\n' \
		'make setup          Install dependencies and initialize .env.local' \
		'make setup-e2e      Install E2E dependencies and headless Chromium' \
		'make init-env       Create .env.local only if absent' \
		'make lock           Resolve dependencies and update poetry.lock' \
		'make shell          Open the Django shell' \
		'make makemigrations Generate catalog migrations' \
		'make migrate        Apply database migrations' \
		'make showmigrations List migration status' \
		'make createsuperuser Create an admin account' \
		'make load-fixture   Load sample inventory (updates matching IDs)' \
		'make load-sample    Alias for load-fixture' \
		'make dump-fixture   Export catalog JSON to standard output' \
		'make dump-sample    Alias for dump-fixture' \
		'make runserver      Start the development server (PORT=8000)' \
		'make run            Alias for runserver' \
		'make test           Run Django integration tests' \
		'make e2e            Run Behave browser scenarios' \
		'make check          Validate Poetry, Django, and migration state' \
		'make verify         Run checks and Django tests'

setup:
	$(POETRY) install
	$(MAKE) init-env

setup-e2e:
	$(POETRY) install --with e2e
	$(MAKE) init-env
	$(POETRY) run python -m playwright install --only-shell chromium

init-env:
	$(POETRY) run python scripts/init_env.py

lock:
	$(POETRY) lock

shell:
	$(MANAGE) shell

makemigrations:
	$(MANAGE) makemigrations catalog

migrate:
	$(MANAGE) migrate

showmigrations:
	$(MANAGE) showmigrations

createsuperuser:
	$(MANAGE) createsuperuser

run: runserver

runserver:
	$(MANAGE) runserver 127.0.0.1:$(PORT)

test:
	$(MANAGE) test

check:
	$(POETRY) check --lock
	$(MANAGE) check
	$(MANAGE) makemigrations --check --dry-run

verify: check test

load-fixture:
	$(MANAGE) loaddata $(FIXTURE)

load-sample: load-fixture

dump-fixture:
	@$(MANAGE) dumpdata catalog.Category catalog.Tag catalog.Product --indent 2

dump-sample: dump-fixture

e2e:
	$(MANAGE) test e2e.runner
