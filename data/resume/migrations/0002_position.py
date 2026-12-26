"""Give the lists a real number so they can be put in any order."""

from django.core.management.color import no_style
from django.db import migrations, models


def backfill(apps, schema_editor):
    def number(obj, field):
        return int("".join(c for c in getattr(obj, field) if c.isdigit()) or 0)

    def set_order(name, key):
        model = apps.get_model("resume", name)
        for n, obj in enumerate(sorted(model.objects.all(), key=key), 1):
            model.objects.filter(pk=obj.pk).update(position=n * 10)

    # newest job first, that is how a resume reads
    set_order("experience", lambda e: -number(e, "start_date"))
    set_order("skill_icon", lambda s: s.pk)


def fix_counters(apps, schema_editor):
    """Rows were once imported with their id, so the next new one could reuse a number and fail."""
    tables = list(apps.get_app_config("resume").get_models())
    for sql in schema_editor.connection.ops.sequence_reset_sql(no_style(), tables):
        schema_editor.execute(sql)


class Migration(migrations.Migration):
    dependencies = [("resume", "0001_initial")]

    operations = [
        migrations.AddField(model_name="experience", name="position", field=models.IntegerField(default=0)),
        migrations.AddField(model_name="skill_icon", name="position", field=models.IntegerField(default=0)),
    ] + [
        migrations.RunPython(backfill, migrations.RunPython.noop),
        migrations.RunPython(fix_counters, migrations.RunPython.noop),
    ]
