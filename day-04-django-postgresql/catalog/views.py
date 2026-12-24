from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .models import Product


def home(request):
    return JsonResponse({"message": "Furniture Hub"})


def product_list(request):
    products = Product.objects.select_related("category")

    category = request.GET.get("category")
    max_price = request.GET.get("max_price")

    if category:
        products = products.filter(category__name__iexact=category)

    if max_price:
        try:
            from decimal import Decimal, InvalidOperation

            price = Decimal(max_price)
            if not price.is_finite() or price < 0:
                raise ValueError

            products = products.filter(price__lte=price)
        except (InvalidOperation, ValueError):
            return JsonResponse({"error": "Invalid price"}, status=400)

    products = products.order_by("price")

    data = list(products.values("id", "name", "price", "category__name"))
    return JsonResponse({"products": data})


def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    return JsonResponse({
        "id": product.id,
        "name": product.name,
        "price": str(product.price),
        "category": product.category.name
    })
