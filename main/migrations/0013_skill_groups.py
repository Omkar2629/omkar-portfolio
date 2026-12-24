from django.db import migrations


def seed(apps, schema_editor):
    skill = apps.get_model("main", "Skill").objects.using(schema_editor.connection.alias)
    for group, names in {
        "Robotics operations": "Linux, Docker, incident triage, telemetry, log analysis",
        "Data engineering & analytics": "SQL, Prefect, n8n, pandas, Power BI, Tableau",
        "Backend development": "Python, Django, Django REST Framework, PostgreSQL, Git",
    }.items():
        for name in names.split(", "):
            if not skill.filter(category__iexact=group, name__iexact=name).exists():
                skill.create(category=group, name=name)


class Migration(migrations.Migration):
    dependencies = [("main", "0012_studio")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
