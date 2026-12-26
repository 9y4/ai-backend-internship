from django.urls import include, path

urlpatterns = [
    path("api-auth/", include("rest_framework.urls")),
    path("api/", include("catalog.api_urls")),
    path("", include("catalog.urls")),
]
