from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('clinical', '0002_ensure_clinical_log_table'),
    ]

    operations = [
        migrations.AddField(
            model_name='clinicallog',
            name='patient_initials',
            field=models.CharField(blank=True, default='', max_length=24),
        ),
        migrations.AddField(
            model_name='clinicallog',
            name='hospital_number',
            field=models.CharField(blank=True, default='', max_length=64),
        ),
        migrations.AddField(
            model_name='clinicallog',
            name='gravida',
            field=models.PositiveSmallIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='clinicallog',
            name='para',
            field=models.PositiveSmallIntegerField(blank=True, null=True),
        ),
    ]
