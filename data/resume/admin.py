from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group, User
from django.db import models

from .admin_base import ItemList, ListAdmin, SingleAdmin
from .models import About, Experience, Intro, Photo, Skill, SkillIcon

admin.site.site_header = admin.site.site_title = "David Grenier"
admin.site.index_title = "Your resume"
admin.site.enable_nav_sidebar = False  # base_site.html has its own menu
admin.site.unregister(Group)
admin.site.unregister(User)


@admin.register(Photo)
class PhotoAdmin(SingleAdmin):
    hint = "The round photo at the top of the menu on your site."


@admin.register(Intro)
class IntroAdmin(SingleAdmin):
    fields = ["title", "text", "email", "content", "pdf"]
    hint = 'Lines like "Location: Montreal" show as a small list above the text.'

    def card(self, i):
        return {"title": i.title, "text": i.text, "body": i.content, "pdf": i.pdf, "pdf_name": "Resume PDF"}


@admin.register(Skill)
class SkillAdmin(ListAdmin):
    fields = ["title", "items"]
    formfield_overrides = {models.TextField: {"widget": ItemList}}
    add_label = "Add a group"

    def card(self, s):
        return {"title": s.title, "tags": s.item_list}


@admin.register(SkillIcon)
class LogoAdmin(ListAdmin):
    layout = "logos"
    add_label = "Add a logo"
    hint = "They show under your skills."

    def card(self, s):
        return {"title": "", "picture": s.file}


@admin.register(Experience)
class ExperienceAdmin(ListAdmin):
    fields = ["title", "job_title", "sub_title", ("start_date", "end_date"), "content"]
    new_goes_first = True
    add_label = "Add a job"

    def card(self, e):
        return {"title": e.title, "text": e.job_title, "side": f"{e.start_date} - {e.end_date}"}


@admin.register(About)
class AboutAdmin(SingleAdmin):
    fields = ["content"]

    def card(self, a):
        return {"title": "", "body": a.content}


@admin.register(User)
class PeopleAdmin(UserAdmin):
    class Meta:
        verbose_name = "People"
        verbose_name_plural = "People"

    list_display = ["username", "first_name", "email", "is_active"]
    list_filter = []
    fieldsets = [
        (None, {"fields": ["username", "password", "first_name", "last_name", "email"]}),
        ("What this person can do", {"fields": ["is_active", "is_staff", "is_superuser"]}),
    ]
