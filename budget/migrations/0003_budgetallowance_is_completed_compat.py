from django.db import migrations, models


def ensure_is_completed_column(apps, schema_editor):
    allowance_model = apps.get_model('budget', 'BudgetAllowance')
    table_name = allowance_model._meta.db_table
    connection = schema_editor.connection

    with connection.cursor() as cursor:
        columns = connection.introspection.get_table_description(cursor, table_name)

    if any(column.name == 'is_completed' for column in columns):
        return

    field = models.BooleanField(default=False, editable=False)
    field.set_attributes_from_name('is_completed')
    schema_editor.add_field(allowance_model, field)


class Migration(migrations.Migration):

    dependencies = [
        ('budget', '0002_seed_expense_categories'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunPython(
                    ensure_is_completed_column,
                    migrations.RunPython.noop,
                ),
            ],
            state_operations=[
                migrations.AddField(
                    model_name='budgetallowance',
                    name='is_completed',
                    field=models.BooleanField(default=False, editable=False),
                ),
            ],
        ),
    ]
