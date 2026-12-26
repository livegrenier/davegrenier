"""What the admin screens show."""

import html
import re

from django import template
from django.contrib import admin
from django.urls import reverse

from ..models import About, Experience, Intro, Photo, Skill, SkillIcon

register = template.Library()

# model, title, icon, name in the menu: same names and order as the site
SECTIONS = [
    (Intro, "Introduction", "user", "Introduction"),
    (Skill, "Skills", "skills", "Skills"),
    (SkillIcon, "Skill logos", "logos", "Skill logos"),
    (Experience, "Work experience", "work", "Experience"),
    (About, "About this website", "site", "About website"),
]


def address(model, page, *args):
    return reverse(f"admin:resume_{model._meta.model_name}_{page}", args=args)


def cards_of(model, things):
    look = admin.site._registry[model]
    return [{**look.card(o), "pk": o.pk, "url": address(model, "change", o.pk)} for o in things]


@register.simple_tag(takes_context=True)
def menu(context):
    opts = context.get("opts")
    return [
        {
            "name": short,
            "icon": icon,
            "url": address(model, "changelist"),
            "here": bool(opts) and opts.model is model,
        }
        for model, _, icon, short in SECTIONS
    ]


@register.simple_tag
def the_photo():
    return Photo.objects.first()


@register.simple_tag
def sections():
    out = []
    for model, name, _, _ in SECTIONS:
        look = admin.site._registry[model]
        single = getattr(look, "single", False)
        things = model.objects.all()[:1] if single else model.objects.all()
        out.append(
            {
                "name": name,
                "url": address(model, "changelist"),
                "single": single,
                "layout": look.layout,
                "add": None if single else address(model, "add"),
                "add_label": getattr(look, "add_label", ""),
                "cards": cards_of(model, things),
            }
        )
    return out


@register.simple_tag
def cards(cl):
    return cards_of(cl.model, cl.result_list)


@register.filter
def plain(text):
    """Only the words, with a space where a paragraph ended."""
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", text)).split())
