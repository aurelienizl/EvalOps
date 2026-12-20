from django.db import migrations, models


def seed_courses(apps, schema_editor):
    apps.get_model("lab", "Task").objects.update(course=models.F("language"))


class Migration(migrations.Migration):
    dependencies = [("lab", "0002_quotareset")]
    operations = [
        migrations.RenameField("task", "section", "course"),
        migrations.AddField("task", "difficulty", models.PositiveSmallIntegerField(default=1)),
        migrations.AlterModelOptions("task", options={"ordering": ("difficulty", "position", "slug")}),
        migrations.RunPython(seed_courses, migrations.RunPython.noop),
    ]
