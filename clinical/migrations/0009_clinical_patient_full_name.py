from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('clinical', '0008_clinical_operation_type_details'),
    ]

    operations = [
        migrations.AddField(
            model_name='clinicallog',
            name='patient_full_name',
            field=models.CharField(blank=True, default='', max_length=150),
        ),
    ]
