from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('clinical', '0006_clinical_other_area'),
    ]

    operations = [
        migrations.AlterField(
            model_name='clinicallog',
            name='operation_type',
            field=models.CharField(
                blank=True,
                choices=[('MAJOR', 'Major'), ('MINOR', 'Minor'), ('OTHER', 'Other')],
                default='',
                max_length=8,
            ),
        ),
    ]
