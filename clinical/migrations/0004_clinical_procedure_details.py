from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('clinical', '0003_clinical_patient_and_hospital_details'),
    ]

    operations = [
        migrations.AddField(
            model_name='clinicallog',
            name='procedure_details',
            field=models.CharField(blank=True, default='', max_length=100),
        ),
    ]
