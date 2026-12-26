"""Skills typed as one block of text become groups, each with its own list."""

from django.db import migrations, models

from resume.richtext import parse_lines


def group_items(lines, name=""):
    """Items typed as "a • b • c", under the heading above them."""
    groups = [(name, [])]
    top = min((line.depth for line in lines), default=0)
    for line, following in zip(lines, [*lines[1:], None], strict=True):
        if line.depth == top and following and following.depth > top:
            groups.append((line.text.rstrip(" :"), []))
        else:
            groups[-1][1].extend(item.strip(" .") for item in line.text.split("•") if item.strip(" ."))
    return [(name, items) for name, items in groups if items]


def split(apps, schema_editor):
    Skill = apps.get_model("resume", "skill")
    position = 0
    for old in list(Skill.objects.order_by("id")):
        for title, items in group_items(parse_lines(old.content), ""):
            position += 10
            Skill.objects.create(title=title, items="\n".join(items), position=position, content="")
        old.delete()


class Migration(migrations.Migration):
    dependencies = [("resume", "0004_model_names")]

    operations = [
        migrations.AddField("skill", "title", models.CharField("group", default="", max_length=200)),
        migrations.AddField("skill", "position", models.IntegerField(default=0)),
        migrations.AddField("skill", "items", models.TextField("skills", default="")),
        migrations.RunPython(split, migrations.RunPython.noop),
        migrations.RemoveField("skill", "content"),
        migrations.AlterModelOptions(
            "skill", {"ordering": ["position", "id"], "verbose_name": "group", "verbose_name_plural": "Skills"}
        ),
    ]
