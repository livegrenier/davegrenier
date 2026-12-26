from django.db import models
from django_ckeditor_5.fields import CKEditor5Field


class Ordered(models.Model):
    """Shown on the page from the lowest number to the highest."""

    position = models.IntegerField(default=0)

    class Meta:
        abstract = True
        ordering = ["position", "id"]


class Photo(models.Model):
    file = models.FileField("photo", default="", upload_to="site_media")

    class Meta:
        verbose_name = verbose_name_plural = "Photo"

    def __str__(self):
        return "Photo"


class About(models.Model):
    content = CKEditor5Field("text", default="")

    class Meta:
        verbose_name = verbose_name_plural = "About this website"

    def __str__(self):
        return "About this website"


class Intro(models.Model):
    title = models.CharField("name", default="", max_length=200)
    text = models.TextField("line under the name", default="")
    content = CKEditor5Field("text", default="")
    email = models.CharField(default="", max_length=200)
    pdf = models.FileField("resume PDF", default="", upload_to="site_media")

    class Meta:
        verbose_name = verbose_name_plural = "Introduction"

    def __str__(self):
        return self.title


class Experience(Ordered):
    title = models.CharField("company", default="", max_length=200)
    job_title = models.CharField(default="", max_length=200)
    sub_title = models.CharField("team or department", default="", max_length=200)
    content = CKEditor5Field("what you did", default="")
    start_date = models.CharField("from", default="", max_length=11, help_text="For example 2022-02-01")
    end_date = models.CharField("to", default="Present", max_length=11, help_text="A date, or Present")

    class Meta(Ordered.Meta):
        verbose_name = "job"
        verbose_name_plural = "Experience"

    def __str__(self):
        return self.title


class Skill(Ordered):
    title = models.CharField("group", default="", max_length=200)
    items = models.TextField("skills", default="")  # one per line

    class Meta(Ordered.Meta):
        verbose_name = "group"
        verbose_name_plural = "Skills"

    def __str__(self):
        return self.title

    @property
    def item_list(self):
        return [line.strip() for line in self.items.splitlines() if line.strip()]


class SkillIcon(Ordered):
    file = models.FileField("logo", default="", upload_to="site_media")

    class Meta(Ordered.Meta):
        verbose_name = "logo"
        verbose_name_plural = "Skill logos"

    def __str__(self):
        return "this logo"
