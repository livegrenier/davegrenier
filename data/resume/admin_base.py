"""The parts of the admin that are the same for every kind of content."""

import json

from django import forms
from django.contrib import admin
from django.contrib.admin.widgets import AdminFileWidget
from django.db import models, transaction
from django.db.models import Max, Min
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import redirect
from django.urls import path, reverse
from django.views.decorators.http import require_POST
from django_ckeditor_5.fields import CKEditor5Field


class FileBox(AdminFileWidget):
    template_name = "resume/file_box.html"

    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
        context["widget"]["is_pdf"] = name == "pdf"
        return context


class ItemList(forms.Textarea):
    """Text with one item per line, edited as a list."""

    template_name = "resume/items.html"


class PlainForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **{**kwargs, "label_suffix": ""})


class PageAdmin(admin.ModelAdmin):
    """card() says how one thing looks on the home screen and in its list."""

    form = PlainForm
    formfield_overrides = {
        models.FileField: {"widget": FileBox},
        models.TextField: {"widget": forms.TextInput},
        CKEditor5Field: {},
    }
    actions = None
    list_per_page = 1000  # all on one screen, so everything can be dragged
    layout = "rows"
    hint = ""

    def card(self, obj):
        return {"title": str(obj)}


class ListAdmin(PageAdmin):
    """Several of the same, put in order by dragging."""

    exclude = ["position"]
    sortable = True
    new_goes_first = False
    add_label = ""

    def save_model(self, request, obj, form, change):
        if not change:
            ends = self.model.objects.aggregate(low=Min("position"), high=Max("position"))
            if ends["low"] is not None:
                obj.position = ends["low"] - 10 if self.new_goes_first else ends["high"] + 10
        super().save_model(request, obj, form, change)

    def get_urls(self):
        name = f"resume_{self.model._meta.model_name}_order"
        return [
            path("order/", self.admin_site.admin_view(require_POST(self.order)), name=name),
            *super().get_urls(),
        ]

    def order(self, request):
        if not self.has_change_permission(request):
            return JsonResponse({}, status=403)
        try:
            ids = [int(i) for i in json.loads(request.body)]
        except (ValueError, TypeError):
            return HttpResponseBadRequest()
        with transaction.atomic():
            things = {o.pk: o for o in self.model.objects.select_for_update()}
            if sorted(ids) != sorted(things):  # added or deleted in another window
                return JsonResponse({}, status=409)
            for n, pk in enumerate(ids, 1):
                self.model.objects.filter(pk=pk).update(position=n * 10)
        return JsonResponse({"saved": True})


class SingleAdmin(PageAdmin):
    """There is only one of these: no list, go straight to it."""

    single = True

    def has_add_permission(self, request):
        return super().has_add_permission(request) and not self.model.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = self.model.objects.first()
        name = f"admin:resume_{self.model._meta.model_name}_"
        return redirect(reverse(name + "change", args=[obj.pk]) if obj else reverse(name + "add"))

    def response_post_save_change(self, request, obj):
        return redirect("admin:index")

    response_post_save_add = response_post_save_change
