"""Pictures at the size they are shown. The originals uploaded here are never touched."""

import hashlib
import os
from functools import cache
from pathlib import Path

from django import template
from django.conf import settings
from django.contrib.staticfiles import finders
from django.templatetags.static import static
from django.utils.html import format_html
from PIL import Image, ImageOps

register = template.Library()


@register.simple_tag
def picture(file, width):
    """{"url", "width", "height"} of a copy at most this wide, made the first time. None if the file is gone."""
    if not file:
        return None
    try:
        stem, changed = Path(file.name).stem, int(os.path.getmtime(file.path))
        name = f"cache/{stem}-{changed}-{width}.webp"
        path = os.path.join(settings.MEDIA_ROOT, name)
        if not os.path.exists(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with Image.open(file.path) as im:
                im = ImageOps.exif_transpose(im)
                im = im.convert("RGBA" if "A" in im.getbands() or "transparency" in im.info else "RGB")
                im.thumbnail((width, 10000), Image.Resampling.LANCZOS)
                im.save(f"{path}.{os.getpid()}", "WEBP", quality=82)
            os.replace(f"{path}.{os.getpid()}", path)
        with Image.open(path) as im:
            return {"url": settings.MEDIA_URL + name, "width": im.width, "height": im.height}
    except FileNotFoundError:
        return None
    except (OSError, ValueError, Image.DecompressionBombError):  # not a picture we can read: show it as it is
        return {"url": file.url, "width": "", "height": ""}


@cache
def file_hash(path):
    return hashlib.md5(Path(finders.find(path)).read_bytes(), usedforsecurity=False).hexdigest()[:8]


@register.simple_tag
def asset(path):
    """Address of our own file, with a version so nobody keeps an old copy after an update."""
    return f"{static(path)}?v={file_hash(path)}"


@register.simple_tag
def icon(name):
    return format_html(
        '<svg class="i" aria-hidden="true"><use href="{}#{}"/></svg>', asset("resume/admin-icons.svg"), name
    )
