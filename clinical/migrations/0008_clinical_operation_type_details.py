from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('clinical', '0007_clinical_other_operation_type'),
    ]

    operations = [
        migrations.AddField(
            model_name='clinicallog',
            name='operation_type_details',
            field=models.CharField(blank=True, default='', max_length=80),
        ),
    ]
