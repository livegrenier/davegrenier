"""Everything the page shows, read from what was typed in the admin."""

import re
from datetime import date

from .models import About, Experience, Intro, Photo, Skill, SkillIcon
from .richtext import clean, group_items, parse_lines, render

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def count(number, word):
    return f"{number} {word}{'s' if number > 1 else ''}" if number else ""


def parse_date(text):
    """(date, label) of "2022-02-01", "2014" or free text. Free text without a year means today."""
    exact = re.match(r"\s*(\d{4})-(\d{1,2})\b", text)
    if exact and 1 <= int(exact[2]) <= 12:
        year, month = int(exact[1]), int(exact[2])
        return date(year, month, 1), f"{MONTHS[month - 1]} {year}"
    year = re.search(r"\b(19|20)\d\d\b", text)
    if year:
        return date(int(year[0]), 1, 1), text.strip()
    return date.today(), text.strip()


def period(item):
    """How the dates of a job or a course are shown."""
    start, start_label = parse_date(item.start_date)
    end, end_label = parse_date(item.end_date)
    if "-" in item.start_date:
        months = max((end.year - start.year) * 12 + end.month - start.month, 0)
    else:  # only years were given
        months = max(end.year - start.year, 0) * 12
    years, months = divmod(months, 12)
    parts = [count(years, "year"), count(months, "month")]
    return {"start": start_label, "end": end_label, "length": " ".join(filter(None, parts))}


def read_intro(html):
    """Short "Location: Montreal" lines become facts, the rest is the text."""
    facts, text = [], []
    for line in parse_lines(html):
        fact = re.match(r"([^:]{2,14}):\s*(\S.*)", line.text)
        if fact and len(line.text) < 90:
            link = re.search(r'<a href="([^"]*)"', line.html)
            facts.append({"label": fact[1].strip(), "value": fact[2], "link": link[1] if link else ""})
        elif line.text.lower().rstrip(" :") != "about me":
            text.append(line)
    return facts, text


def page_content():
    intro = Intro.objects.first() or Intro()
    skill = Skill.objects.first() or Skill()
    about = About.objects.first() or About()
    facts, text = read_intro(intro.content)
    return {
        "intro": intro,
        "name": intro.title.title(),
        "photo": Photo.objects.first(),
        "facts": facts,
        "text": render(text),
        "description": text[0].text if text else intro.text,
        "skills": group_items(parse_lines(skill.content)),
        "logos": SkillIcon.objects.all(),
        "jobs": [{"job": job, "text": clean(job.content), **period(job)} for job in Experience.objects.all()],
        "about": clean(about.content),
    }
