from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("resume", "0003_labels")]

    operations = [
        migrations.RenameModel("skill_icon", "SkillIcon"),
        # shown nowhere since the redesign
        migrations.RemoveField("experience", "number_list"),
        migrations.RemoveField("intro", "pdf_icon"),
        migrations.RemoveField("intro", "subtitle"),
        migrations.RemoveField("about", "title"),
        migrations.RemoveField("skill", "title"),
        migrations.AlterModelOptions(
            "about", {"verbose_name": "About this website", "verbose_name_plural": "About this website"}
        ),
        migrations.AlterModelOptions("skill", {"verbose_name": "Skills", "verbose_name_plural": "Skills"}),
    ]
