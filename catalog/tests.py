from django.test import TestCase
from django.urls import reverse

from .models import Category, Product, Tag


class ProductFilterViewTests(TestCase):
	def setUp(self):
		electronics = Category.objects.create(name="Electronics")
		books = Category.objects.create(name="Books")

		sale = Tag.objects.create(name="Sale")
		new = Tag.objects.create(name="New")

		phone = Product.objects.create(
			name="Phone",
			description="Lightweight phone with great battery life",
			category=electronics,
		)
		phone.tags.add(sale)

		novel = Product.objects.create(
			name="Novel",
			description="A mystery story for weekend reading",
			category=books,
		)
		novel.tags.add(new)

	def test_search_by_description(self):
		response = self.client.get(reverse("product_list"), {"q": "battery"})
		self.assertContains(response, "Phone")
		self.assertNotContains(response, "Novel")

	def test_filter_by_category(self):
		books = Category.objects.get(name="Books")
		response = self.client.get(reverse("product_list"), {"category": books.id})
		self.assertContains(response, "Novel")
		self.assertNotContains(response, "Phone")

	def test_filter_by_tags(self):
		sale = Tag.objects.get(name="Sale")
		response = self.client.get(reverse("product_list"), {"tags": [sale.id]})
		self.assertContains(response, "Phone")
		self.assertNotContains(response, "Novel")

	def test_combined_filters(self):
		electronics = Category.objects.get(name="Electronics")
		sale = Tag.objects.get(name="Sale")
		response = self.client.get(
			reverse("product_list"),
			{"q": "battery", "category": electronics.id, "tags": [sale.id]},
		)
		self.assertContains(response, "Phone")
		self.assertNotContains(response, "Novel")
