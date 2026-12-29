from django.urls import path

from . import api_views

urlpatterns = [
    path("products/", api_views.ProductListAPI.as_view()),
    path("products/<int:pk>/", api_views.ProductDetailAPI.as_view()),
    path("products/<int:pk>/supplier/", api_views.supplier_stock),
    path("categories/", api_views.CategoryListAPI.as_view()),
    path("categories/<int:pk>/", api_views.CategoryDetailAPI.as_view()),
    path("recommendations/", api_views.RecommendationAPI.as_view()),
]
