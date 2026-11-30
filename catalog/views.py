from django.shortcuts import render

from .models import Category, Product, Tag


def product_list(request):
	query = request.GET.get("q", "").strip()
	category_id = request.GET.get("category", "").strip()
	tag_ids = request.GET.getlist("tags")

	products = Product.objects.select_related("category").prefetch_related("tags")

	if query:
		products = products.filter(description__icontains=query)

	if category_id:
		products = products.filter(category_id=category_id)

	if tag_ids:
		products = products.filter(tags__id__in=tag_ids).distinct()

	context = {
		"products": products,
		"categories": Category.objects.all(),
		"tags": Tag.objects.all(),
		"selected_query": query,
		"selected_category": category_id,
		"selected_tags": [str(tag_id) for tag_id in tag_ids],
	}
	return render(request, "catalog/product_list.html", context)
