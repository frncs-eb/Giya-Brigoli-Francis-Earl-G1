from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('clinical', '0004_clinical_procedure_details'),
    ]

    operations = [
        migrations.AddField(model_name='clinicallog', name='term_count', field=models.PositiveSmallIntegerField(blank=True, null=True)),
        migrations.AddField(model_name='clinicallog', name='preterm_count', field=models.PositiveSmallIntegerField(blank=True, null=True)),
        migrations.AddField(model_name='clinicallog', name='abortion_count', field=models.PositiveSmallIntegerField(blank=True, null=True)),
        migrations.AddField(model_name='clinicallog', name='living_count', field=models.PositiveSmallIntegerField(blank=True, null=True)),
        migrations.AddField(model_name='clinicallog', name='multiple_count', field=models.PositiveSmallIntegerField(blank=True, null=True)),
        migrations.AddField(model_name='clinicallog', name='operation_type', field=models.CharField(blank=True, choices=[('MAJOR', 'Major'), ('MINOR', 'Minor')], default='', max_length=8)),
        migrations.AddField(model_name='clinicallog', name='procedure_role', field=models.CharField(blank=True, choices=[('ASSIST', 'Assist'), ('SCRUB', 'Scrub'), ('CIRCULATE', 'Circulate'), ('OTHER', 'Other')], default='', max_length=12)),
        migrations.AddField(model_name='clinicallog', name='role_details', field=models.CharField(blank=True, default='', max_length=80)),
        migrations.AddField(model_name='clinicallog', name='end_time', field=models.TimeField(blank=True, null=True)),
    ]
