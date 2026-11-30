import logging

from django.db import DatabaseError
from django.http import HttpResponse
from django.shortcuts import render
from django.template.loader import render_to_string

from .forms import ProductSearchForm
from .models import Product
from .queries import filter_products


logger = logging.getLogger(__name__)


def product_list(request):
    try:
        form = ProductSearchForm(request.GET)
        products = None
        if form.is_valid():
            products = (
                Product.objects.select_related("category")
                .prefetch_related("tags")
                .order_by("name", "pk")
            )
            products = filter_products(products, **form.cleaned_data)

        return render(
            request,
            "catalog/product_list.html",
            {"form": form, "products": products},
        )
    except DatabaseError:
        logger.exception(
            "Database error while loading the product catalog",
            extra={"path": request.path, "method": request.method},
        )
        return HttpResponse(
            render_to_string("errors/503.html"),
            status=503,
            headers={"Cache-Control": "no-store"},
        )
