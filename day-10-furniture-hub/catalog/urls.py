from django.urls import path
from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.product_list, name="list"),
    path("products/new/", views.product_form, name="create"),
    path("products/<int:pk>/", views.product_detail, name="detail"),
    path("products/<int:pk>/edit/", views.product_form, name="edit"),
    path("products/<int:pk>/delete/", views.product_delete, name="delete"),
]
