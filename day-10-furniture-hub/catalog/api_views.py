import logging

from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView, ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from .models import Category, Product
from .serializers import (
    CategorySerializer,
    ProductFilterSerializer,
    ProductSerializer,
    RecommendationSerializer,
)
from .services import (
    SupplierError,
    SupplierTimeout,
    filter_products,
    get_supplier_stock,
    recommend_products,
)

logger = logging.getLogger(__name__)


class ProductPagination(PageNumberPagination):
    page_size = 2


class ProductListAPI(ListCreateAPIView):
    serializer_class = ProductSerializer
    pagination_class = ProductPagination

    def get_queryset(self):
        filters = ProductFilterSerializer(data=self.request.query_params.dict())
        filters.is_valid(raise_exception=True)
        products = Product.objects.order_by("id")
        return filter_products(products, filters.validated_data)


class ProductDetailAPI(RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]


class RecommendationAPI(ListAPIView):
    serializer_class = ProductSerializer
    pagination_class = ProductPagination

    def get_queryset(self):
        params = RecommendationSerializer(data=self.request.query_params.dict())
        params.is_valid(raise_exception=True)
        return recommend_products(Product.objects.all(), **params.validated_data)


class CategoryListAPI(ListCreateAPIView):
    queryset = Category.objects.order_by("name", "id")
    serializer_class = CategorySerializer


class CategoryDetailAPI(RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def perform_destroy(self, instance):
        if instance.products.exists():
            raise ValidationError({"detail": "Move the products to another category first."})
        instance.delete()


@api_view(["GET"])
def supplier_stock(request, pk):
    product = get_object_or_404(Product, pk=pk)
    try:
        stock = get_supplier_stock(settings.SUPPLIER_URL, product.name)
    except SupplierTimeout as error:
        logger.warning("Supplier timeout for product %s", pk)
        return Response({"detail": str(error)}, status=status.HTTP_504_GATEWAY_TIMEOUT)
    except SupplierError as error:
        logger.warning("Supplier error for product %s: %s", pk, error)
        return Response({"detail": str(error)}, status=status.HTTP_502_BAD_GATEWAY)

    if stock is None:
        return Response({"detail": "Supplier does not list this product."},
                        status=status.HTTP_404_NOT_FOUND)
    return Response({"name": product.name, "supplier_stock": stock})
