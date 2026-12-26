from django.shortcuts import render

from .content import page_content


def index(request):
    return render(request, "index.html", page_content())
