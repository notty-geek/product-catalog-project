from unittest.mock import patch

from django.db import OperationalError, connection
from django.db.models import ProtectedError
from django.test import RequestFactory, TestCase
from django.urls import reverse

from .models import Category, Product, Tag
from .views import product_list


class CatalogRelationshipTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name="Kitchen")
        cls.product = Product.objects.create(
            name="Mug", description="Stoneware mug", category=cls.category
        )

    def test_category_can_be_deleted_after_its_product_is_reassigned(self):
        with self.assertRaises(ProtectedError):
            self.category.delete()

        replacement = Category.objects.create(name="Tableware")
        self.product.category = replacement
        self.product.save()
        self.category.delete()

        self.product.refresh_from_db()
        self.assertEqual(self.product.category, replacement)

    def test_deleting_shared_tag_preserves_products_and_their_other_tags(self):
        bowl = Product.objects.create(
            name="Bowl", description="Stoneware bowl", category=self.category
        )
        shared_tag = Tag.objects.create(name="Stoneware")
        other_tag = Tag.objects.create(name="Gift")
        self.product.tags.add(shared_tag, other_tag)
        bowl.tags.add(shared_tag)

        shared_tag.delete()

        self.assertCountEqual(self.category.products.all(), [self.product, bowl])
        self.assertEqual(list(self.product.tags.all()), [other_tag])
        self.assertFalse(bowl.tags.exists())


class ProductListTests(TestCase):
    fixtures = ["sample_catalog"]

    @classmethod
    def setUpTestData(cls):
        cls.boxes = Category.objects.get(name="Boxes and Enclosures")
        cls.prefab = Tag.objects.get(name="Prefab Ready")
        cls.electrical = Tag.objects.get(name="Electrical")
        cls.bulk = Tag.objects.get(name="Bulk Pack")

    def test_sample_inventory_counts(self):
        self.assertEqual(Category.objects.count(), 5)
        self.assertEqual(Tag.objects.count(), 10)
        self.assertEqual(Product.objects.count(), 20)

    def assert_products(self, params, expected):
        response = self.client.get(reverse("product-list"), params)
        self.assertEqual(response.status_code, 200)
        names = [product.name for product in response.context["products"]]
        self.assertEqual(names, sorted(expected))
        for name in expected:
            self.assertContains(response, f"<h3>{name}</h3>", count=1, html=True)
        return response

    def test_blank_and_whitespace_only_searches_show_the_full_catalog(self):
        expected = list(Product.objects.values_list("name", flat=True))
        for params in ({}, {"description": "  ", "category": ""}):
            with self.subTest(params=params):
                response = self.assert_products(params, expected)
                self.assertContains(response, "Category: Boxes and Enclosures")
                self.assertContains(response, "Tags:")

    def test_description_matches_one_trimmed_case_insensitive_substring(self):
        self.assert_products({"description": "  ID cOpP  "}, ["12 AWG THHN Copper Wire - Black"])
        response = self.assert_products({"description": "THHN"}, [])
        self.assertContains(response, "No products found.")

    def test_category_alone(self):
        self.assert_products(
            {"category": self.boxes.pk},
            [
                "4-inch Square Junction Box",
                "Box Layout Template",
                "Portable Site Storage Enclosure",
                "Weatherproof Single-Gang Box",
            ],
        )

    def test_all_selected_tags_are_required_and_repeat_ids_do_not_duplicate_results(self):
        self.assert_products(
            {"tags": [self.prefab.pk]},
            ["4-inch Square Junction Box", "Prewired Duplex Receptacle Assembly"],
        )
        self.assert_products(
            {"tags": [self.electrical.pk, self.bulk.pk, self.electrical.pk]},
            ["12 AWG THHN Copper Wire - Black", "4-inch Square Junction Box"],
        )

    def test_combined_filters_and_no_matches(self):
        params = {
            "description": "  JUNCTION  ",
            "category": self.boxes.pk,
            "tags": [self.prefab.pk, self.electrical.pk],
        }
        self.assert_products(params, ["4-inch Square Junction Box"])
        response = self.assert_products({**params, "description": "copper"}, [])
        self.assertContains(response, "No products found.")

    def test_invalid_choices_show_field_errors(self):
        for field in ("tags", "category"):
            with self.subTest(field=field):
                response = self.client.get(reverse("product-list"), {field: "invalid"})
                self.assertIn(field, response.context["form"].errors)
                self.assertContains(response, response.context["form"].errors[field][0])
                self.assertNotContains(response, "<h3>4-inch Square Junction Box</h3>", html=True)


class ProductListDatabaseErrorTests(TestCase):
    fixtures = ["sample_catalog"]

    def assert_unavailable(self, response, logs):
        self.assertContains(response, "Catalog temporarily unavailable", status_code=503)
        self.assertTemplateUsed(response, "errors/503.html")
        self.assertNotContains(response, "No products found", status_code=503)
        self.assertNotContains(response, "internal database details", status_code=503)
        self.assertNotContains(response, "<form", status_code=503)
        self.assertEqual(response.headers["Cache-Control"], "no-store")
        self.assertEqual(len(logs.records), 1)
        record = logs.records[0]
        self.assertEqual(record.levelname, "ERROR")
        self.assertIsInstance(record.exc_info[1], OperationalError)
        self.assertEqual(record.path, reverse("product-list"))
        self.assertEqual(record.method, "GET")
        self.assertFalse(hasattr(record, "query"))

    def test_lazy_product_and_prefetch_failures_return_503(self):
        for table in ('"catalog_product"', '"catalog_product_tags"'):
            for params in ({}, {"description": "junction"}):
                with self.subTest(table=table, params=params):
                    def fail_selected_query(execute, sql, params, many, context):
                        if table in sql:
                            raise OperationalError("internal database details")
                        return execute(sql, params, many, context)

                    with self.assertLogs("catalog.views", level="ERROR") as logs:
                        with connection.execute_wrapper(fail_selected_query):
                            response = self.client.get(reverse("product-list"), params)
                    self.assert_unavailable(response, logs)

    def test_outage_during_validation_or_form_rendering_returns_503(self):
        category = Category.objects.get(name="Boxes and Enclosures")
        for params in ({}, {"category": category.pk}, {"category": "invalid"}):
            with self.subTest(params=params):
                def fail_all_queries(execute, sql, params, many, context):
                    raise OperationalError("internal database details")

                with self.assertLogs("catalog.views", level="ERROR") as logs:
                    with connection.execute_wrapper(fail_all_queries):
                        response = self.client.get(reverse("product-list"), params)
                self.assert_unavailable(response, logs)

    def test_programming_errors_are_not_caught_as_database_failures(self):
        request = RequestFactory().get(reverse("product-list"))
        with patch("catalog.views.filter_products", side_effect=ValueError("query bug")):
            with self.assertRaisesRegex(ValueError, "query bug"):
                product_list(request)
