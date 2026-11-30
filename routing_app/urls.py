from django.urls import path

from . import views


urlpatterns = [
    path("hello/<str:name>/<int:year>/", views.hello, name="hello"),
    path("hello2/", views.hello2, name="hello2"),
    path("hello3/", views.hello3, name="hello3"),
    path("comp/", views.comp, name="comp"),
    path("decomp/", views.decomp, name="decomp"),
]
