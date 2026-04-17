from django.db import migrations


def repair_missing_columns(apps, schema_editor):
    connection = schema_editor.connection
    introspection = connection.introspection
    existing_tables = set(introspection.table_names())

    model_labels = ["Book", "BookChunk", "QAHistory", "AIResponseCache"]

    with connection.cursor() as cursor:
        for label in model_labels:
            model = apps.get_model("books", label)
            table_name = model._meta.db_table
            if table_name not in existing_tables:
                continue

            existing_columns = {
                column.name for column in introspection.get_table_description(cursor, table_name)
            }

            for field in model._meta.local_fields:
                if field.primary_key or field.auto_created or field.remote_field:
                    continue
                if field.column in existing_columns:
                    continue
                schema_editor.add_field(model, field)


class Migration(migrations.Migration):
    atomic = False
    
    dependencies = [
        ("books", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(repair_missing_columns, migrations.RunPython.noop),
    ]
