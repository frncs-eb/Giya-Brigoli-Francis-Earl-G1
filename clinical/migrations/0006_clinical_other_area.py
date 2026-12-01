from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('clinical', '0005_area_specific_clinical_details'),
    ]

    operations = [
        migrations.AddField(
            model_name='clinicallog',
            name='area_details',
            field=models.CharField(blank=True, default='', max_length=100),
        ),
        migrations.AlterField(
            model_name='clinicallog',
            name='area',
            field=models.CharField(choices=[('OR', 'OR'), ('DR', 'DR'), ('OTHER', 'Other')], max_length=5),
        ),
    ]
