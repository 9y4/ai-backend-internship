from django.urls import path
from .api_views import ProductListAPI, ProductDetailAPI

urlpatterns = [
    path("products/", ProductListAPI.as_view()),
    path("products/<int:pk>/", ProductDetailAPI.as_view()),
]
