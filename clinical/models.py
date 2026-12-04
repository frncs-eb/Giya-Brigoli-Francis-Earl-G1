from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from .suggestions import CASES_BY_AREA


class ClinicalLog(models.Model):
    class Area(models.TextChoices):
        OR = 'OR', 'OR'
        DR = 'DR', 'DR'
        OTHER = 'OTHER', 'Other'

    class OperationType(models.TextChoices):
        MAJOR = 'MAJOR', 'Major'
        MINOR = 'MINOR', 'Minor'
        OTHER = 'OTHER', 'Other'

    class ProcedureRole(models.TextChoices):
        ASSIST = 'ASSIST', 'Assist'
        SCRUB = 'SCRUB', 'Scrub'
        CIRCULATE = 'CIRCULATE', 'Circulate'
        OTHER = 'OTHER', 'Other'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='clinical_logs')
    hospital = models.CharField(max_length=100)
    patient_initials = models.CharField(max_length=24, blank=True, default='')
    patient_full_name = models.CharField(max_length=150, blank=True, default='')
    hospital_number = models.CharField(max_length=64, blank=True, default='')
    gravida = models.PositiveSmallIntegerField(null=True, blank=True)
    para = models.PositiveSmallIntegerField(null=True, blank=True)
    procedure_details = models.CharField(max_length=100, blank=True, default='')
    operation_type_details = models.CharField(max_length=80, blank=True, default='')
    term_count = models.PositiveSmallIntegerField(null=True, blank=True)
    preterm_count = models.PositiveSmallIntegerField(null=True, blank=True)
    abortion_count = models.PositiveSmallIntegerField(null=True, blank=True)
    living_count = models.PositiveSmallIntegerField(null=True, blank=True)
    multiple_count = models.PositiveSmallIntegerField(null=True, blank=True)
    operation_type = models.CharField(max_length=8, choices=OperationType.choices, blank=True, default='')
    procedure_role = models.CharField(max_length=12, choices=ProcedureRole.choices, blank=True, default='')
    role_details = models.CharField(max_length=80, blank=True, default='')
    end_time = models.TimeField(null=True, blank=True)
    duty_date = models.DateField()
    duty_time = models.TimeField()
    area = models.CharField(max_length=5, choices=Area.choices)
    area_details = models.CharField(max_length=100, blank=True, default='')
    case_type = models.CharField(max_length=100)

    class Meta:
        ordering = ['-duty_date', '-duty_time']

    def clean(self):
        super().clean()
        if self.area == self.Area.OTHER and not (self.area_details or '').strip():
            raise ValidationError({'area_details': 'Specify the area.'})
        if self.area != self.Area.OTHER:
            self.area_details = ''
        if self.area and self.case_type and self.case_type not in CASES_BY_AREA.get(self.area, ()):
            raise ValidationError({'case_type': 'Choose a case that matches the selected area.'})

    def __str__(self):
        return f'{self.hospital} — {self.get_area_display()} — {self.duty_date}'
