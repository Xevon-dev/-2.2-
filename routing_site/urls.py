from django.urls import include, path


urlpatterns = [
    path("", include("routing_app.urls")),
]
