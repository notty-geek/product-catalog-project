import logging

from django.db import DatabaseError
from django.shortcuts import render

from .forms import ProductSearchForm
from .models import Product
from .queries import filter_products


logger = logging.getLogger(__name__)


def product_list(request):
    form = ProductSearchForm(request.GET)
    products = None
    error_message = None
    if form.is_valid():
        products = (
            Product.objects.select_related("category")
            .prefetch_related("tags")
            .order_by("name", "pk")
        )
        if form.has_changed():
            try:
                products = filter_products(products, **form.cleaned_data)
            except DatabaseError:
                logger.exception(
                    "Database error while filtering products",
                    extra={"path": request.path, "query": request.GET.urlencode()},
                )
                error_message = "We could not load filtered products right now."
                products = Product.objects.none()

    return render(
        request,
        "catalog/product_list.html",
        {"form": form, "products": products, "error_message": error_message},
    )
