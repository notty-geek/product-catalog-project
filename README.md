# Product catalog

A Django take-home project for searching product descriptions and filtering products by category and tags. You can manage products, categories, and tags in Django admin using a local SQLite database.

## Run locally

Requires Python 3.12+ (below 4.0) and Poetry 2.x. Tested locally with Python 3.14.5 and Django 6.1.3. Install Poetry separately from the project's environment, for example with pipx:

```sh
pipx install 'poetry>=2,<3'
```

From the directory containing `manage.py`, run:

```sh
poetry env use python3
make setup
make migrate
make load-fixture
make createsuperuser
make runserver
```

Use a supported Python executable in `poetry env use` (for example `python3.14`). `poetry.toml` requests an in-project `.venv`; an already activated environment may be reused. Deactivate unrelated environments before setup. No manual activation is needed: Make targets use `poetry run`.

The current Django settings use a development signing key and DEBUG=True. Configure secure production settings before deployment.

## Dependency management

`pyproject.toml` defines dependencies and `poetry.lock` pins the resolved versions. Commit both when changing dependencies. This is a Django application, so Poetry runs in dependency-only mode rather than installing the repository as a package. The old requirements files are replaced by these Poetry files.

- `make setup`: install locked application dependencies.
- `make setup-e2e`: install the optional `e2e` dependency group and headless Chromium.
- `make lock`: refresh the lockfile after editing dependency declarations.
- `make check`: validate the lockfile, Django configuration, and migration drift.
- `make verify`: run checks and Django integration tests; browser tests remain separate.
- `make help`: list all available commands.

### Management shortcuts

```sh
make shell
make createsuperuser
make makemigrations
make migrate
make showmigrations
make run PORT=8001
```

`make run` aliases `make runserver`; `make load-sample` aliases `make load-fixture`. Both run targets bind to localhost, with port 8000 by default.

To export categories, tags, and products as loadable JSON:

```sh
make dump-fixture > sample_catalog.export.json
```

`make dump-sample` is an equivalent alias. Export includes product timestamps and tag relationships but excludes users and sessions. Review exported data before sharing or committing it; use a separate output path rather than overwriting the tracked fixture directly.

Use `poetry add <package>` for an application dependency and `poetry add --group e2e <package>` for a browser-test dependency. Run management commands not covered by Make with `poetry run python manage.py <command>`.

Sign in with the superuser account you just created at [Django admin](http://127.0.0.1:8000/admin/). Migrations create `db.sqlite3` in the project root. Git ignores this local database. The local database also stores the admin account.

On a fresh database, `loaddata sample_catalog` loads 5 categories, 10 tags, and 20 products from the [sample fixture](catalog/fixtures/sample_catalog.json). The fictional electrical-contractor inventory is inspired by the procurement, inventory, tools, and prefabrication workflows described on [Remarcable's website](https://www.remarcable.com/). It is not an official Remarcable catalog or a source of verified product specifications.

Categories cover Wire and Cable, Conduit and Fittings, Boxes and Enclosures, Wiring Devices, and Tools and Equipment. Tags describe material staging and usage, such as Warehouse Stock, Bulk Pack, Electrical, and Prefab Ready. In admin, open **Products → 4-inch Square Junction Box** to see its Boxes and Enclosures category and Bulk Pack, Prefab Ready, and Electrical tags.

To load the updated sample inventory after migrations:

```sh
make migrate
make load-fixture
```

The fixture retains its original primary keys. Loading it updates records with those IDs and their tag assignments; it does not delete unrelated records. Back up a populated database first, and use a fresh database for an exact sample dataset.

## Catalog models

Each product requires a name, a description, and one category. Products can share a category and can have any number of tags, including zero. Category names are unique among categories, and tag names are unique among tags.

To delete a category in use, first reassign its products. Deleting a tag removes it from all associated products and preserves the products themselves.

## Search and filters

Open the [product catalog](http://127.0.0.1:8000/) to browse all products. The GET form accepts a description, one category, and any number of tags. Clear filters returns to the full catalog.

Search trims the text and matches it as one case-insensitive substring of the description. A product must match the selected category and **every** selected tag. Empty fields impose no restriction. Searching for `junction` with the Boxes and Enclosures category and the Prefab Ready and Electrical tags returns only 4-inch Square Junction Box.

## Tests

```sh
make test
make setup-e2e
make e2e
```

`make setup-e2e` is needed initially and after browser dependency upgrades. Subsequent browser runs only need `make e2e`. The Django integration tests and Behave browser scenarios load the sample fixture into disposable test databases; the local development database is unchanged. `make test` does not run browser tests.
