# Product catalog

A Django take-home project for searching product descriptions and filtering products by category and tags. You can manage products, categories, and tags in Django admin using a local SQLite database.

## Run locally

Tested with Python 3.14.5 and Django 5.2.19. From the directory containing `manage.py`, run the following on macOS or Linux.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export DJANGO_SECRET_KEY="$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')"
python manage.py migrate
python manage.py loaddata sample_catalog
python manage.py createsuperuser
python manage.py runserver
```

The export sets a random signing key for the current shell. When opening a new shell, activate the virtual environment and set `DJANGO_SECRET_KEY` again. Reuse the same value from your private environment settings to keep existing admin sessions valid across restarts.

Sign in with the superuser account you just created at [Django admin](http://127.0.0.1:8000/admin/). Migrations create `db.sqlite3` in the project root. Git ignores this local database, which also stores the admin account.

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
