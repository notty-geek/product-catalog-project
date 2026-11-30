PYTHON ?= .venv/bin/python
MANAGE := $(PYTHON) manage.py
FIXTURE := catalog/fixtures/sample_catalog.json

.PHONY: migrate runserver test check load-fixture e2e

migrate:
	$(MANAGE) migrate

runserver:
	$(MANAGE) runserver

test:
	$(MANAGE) test

check:
	$(MANAGE) check

load-fixture:
	$(MANAGE) loaddata $(FIXTURE)

e2e:
	$(MANAGE) test e2e.runner
