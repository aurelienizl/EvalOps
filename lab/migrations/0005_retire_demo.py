from django.db import migrations


def retire(apps, schema_editor):
    Task = apps.get_model("lab", "Task")
    Attempt = apps.get_model("lab", "Attempt")
    Reset = apps.get_model("lab", "QuotaReset")
    demos = {
        "C": {
            "hello": "Hello World",
            "fibo": "Fibonacci numbers",
            "trees": "Binary search trees",
        },
        "Python": {
            "rotate": "Rotate a list",
            "brackets": "Balanced brackets",
            "words": "Word frequencies",
            "intervals": "Merge intervals",
        },
    }
    for course, titles in demos.items():
        for slug, title in titles.items():
            Task.objects.filter(pk=slug, course=course, title=title).update(
                published=False
            )
    # The new stack assignment reuses the demo's folder. Keep prior scores
    # and quota history attached to a separate, unpublished assignment.
    old = Task.objects.filter(
        pk="stack", course="C", title="Stack", difficulty=2, position=3
    ).first()
    if old:
        old.pk = old.workdir = "stack-legacy"
        old.published = False
        old.save(force_insert=True)
        for model in (Attempt, Reset, apps.get_model("lab", "Document")):
            model.objects.filter(task_id="stack").update(task_id=old.pk)
        Task.objects.filter(pk="stack").delete()


class Migration(migrations.Migration):
    dependencies = [("lab", "0004_document")]
    operations = [migrations.RunPython(retire, migrations.RunPython.noop)]
