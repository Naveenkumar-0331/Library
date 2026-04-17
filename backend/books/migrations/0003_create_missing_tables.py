from django.db import migrations

def create_missing_tables(apps, schema_editor):
    existing_tables = set(schema_editor.connection.introspection.table_names(schema_editor.connection.cursor()))
    
    model_labels = ["QAHistory", "AIResponseCache"]
    
    for label in model_labels:
        model = apps.get_model("books", label)
        if model._meta.db_table not in existing_tables:
            schema_editor.create_model(model)

class Migration(migrations.Migration):
    atomic = False

    dependencies = [
        ("books", "0002_repair_missing_columns"),
    ]

    operations = [
        migrations.RunPython(create_missing_tables, migrations.RunPython.noop),
    ]
