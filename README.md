# Product Catalog Django Project

This project satisfies the take-home assignment requirements for products, categories, and tags with combined search/filter support.

## Project Structure

- `config/settings.py` and `config/urls.py` contain project settings and root URLs.
- `catalog/` contains models, admin setup, views, templates, and tests.

## Implemented Features

- Models and relationships:
  - `Category`
  - `Tag`
  - `Product` with `ForeignKey` to category and `ManyToManyField` to tags
- Admin support for easy data entry with search/filter controls.
- Product listing page with combined filters:
  - search by description
  - filter by category
  - filter by one or more tags

## Quick Start

```bash
cd /Users/sahil/PycharmProjects/product-catalog-project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Then open:

- App page: `http://127.0.0.1:8000/`
- Admin page: `http://127.0.0.1:8000/admin/`

## Load Sample Fixture

```bash
cd /Users/sahil/PycharmProjects/product-catalog-project
make load-fixture
```

This loads `catalog/fixtures/sample_catalog.json`.

## Data Population (Admin)

Use the Django admin interface to create sample data:

- At least 5 categories
- At least 10 tags
- At least 20 products

For each product, assign one category and one or more tags.

## Run Tests

```bash
cd /Users/sahil/PycharmProjects/product-catalog-project
source .venv/bin/activate
python manage.py test
python manage.py check
```

## Make Targets

```bash
cd /Users/sahil/PycharmProjects/product-catalog-project
make migrate
make runserver
make test
make check
make load-fixture
```



