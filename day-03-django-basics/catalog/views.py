from django.http import JsonResponse

products = [
    {"id": 1, "name": "Sofa", "price": 1500},
    {"id": 2, "name": "Chair", "price": 450}
]


def home(request):
    return JsonResponse({"message": "Welcome to Furniture Hub"})


def product_list(request):
    return JsonResponse({"products": products})


def product_detail(request, product_id):
    for product in products:
        if product["id"] == product_id:
            return JsonResponse(product)

    return JsonResponse({"error": "Product not found"}, status=404)
