from django.urls import include, path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("ckeditor5/", include("django_ckeditor_5.urls")),
]
