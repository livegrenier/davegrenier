from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("", include("resume.urls")),
    # the home screen of the admin already shows everything in this app
    path("admin/resume/", RedirectView.as_view(pattern_name="admin:index")),
    path("admin/", admin.site.urls),
]
