from django import forms

from .models import ClinicalLog
from .suggestions import CASES_BY_AREA


class ClinicalLogForm(forms.ModelForm):
    procedure_details = forms.CharField(label='Specify the procedure', required=False, max_length=100)
    role_details = forms.CharField(label='Specify the role', required=False, max_length=80)
    gravida = forms.IntegerField(label='G — Gravida', required=False, min_value=0)
    term_count = forms.IntegerField(label='T — Term births', required=False, min_value=0)
    preterm_count = forms.IntegerField(label='P — Preterm births', required=False, min_value=0)
    abortion_count = forms.IntegerField(label='A — Abortions', required=False, min_value=0)
    living_count = forms.IntegerField(label='L — Living children', required=False, min_value=0)
    multiple_count = forms.IntegerField(label='M — Multiple births', required=False, min_value=0)

    class Meta:
        model = ClinicalLog
        fields = ['patient_initials', 'hospital_number', 'hospital', 'area', 'case_type', 'procedure_details', 'duty_date', 'duty_time', 'end_time', 'operation_type', 'procedure_role', 'role_details', 'gravida', 'term_count', 'preterm_count', 'abortion_count', 'living_count', 'multiple_count']
        widgets = {
            'duty_date': forms.DateInput(attrs={'type': 'date'}),
            'duty_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        selected_area = self.data.get('area') or self.initial.get('area') or getattr(self.instance, 'area', '')
        cases = CASES_BY_AREA.get(selected_area, [])
        self.fields['case_type'].widget = forms.Select(choices=[('', 'Choose a case')] + [(case, case) for case in cases])
        self.fields['case_type'].widget.attrs['data-case-select'] = 'true'
        self.fields['patient_initials'].label = 'Patient initials (no full name)'
        self.fields['hospital_number'].label = 'Hospital number'
        self.fields['hospital'].label = 'Hospital name'
        self.fields['case_type'].label = 'Procedure performed'
        self.fields['procedure_details'].widget.attrs['placeholder'] = 'Enter the specific procedure'
        self.fields['role_details'].widget.attrs['placeholder'] = 'Enter the specific role'
        self.fields['duty_date'].label = 'Operation date' if selected_area == ClinicalLog.Area.OR else 'Date of delivery'
        self.fields['duty_time'].label = 'Time started' if selected_area == ClinicalLog.Area.OR else 'Time of delivery'
        self.fields['end_time'].label = 'Time ended'
        if selected_area == ClinicalLog.Area.OR:
            self.fields['operation_type'].required = True
            self.fields['procedure_role'].required = True
            self.fields['end_time'].required = True
            self.fields['procedure_role'].label = 'Operating role'
        elif selected_area == ClinicalLog.Area.DR:
            for field_name in ('gravida', 'term_count', 'preterm_count', 'abortion_count', 'living_count', 'multiple_count'):
                self.fields[field_name].required = True

    def clean(self):
        cleaned = super().clean()
        area = cleaned.get('area')
        case_type = cleaned.get('case_type')
        if area and case_type not in CASES_BY_AREA.get(area, []):
            self.add_error('case_type', 'Choose a case from the selected OR or DR list.')
        if area == ClinicalLog.Area.OR:
            for field_name in ('gravida', 'term_count', 'preterm_count', 'abortion_count', 'living_count', 'multiple_count'):
                cleaned[field_name] = None
            if cleaned.get('duty_time') and cleaned.get('end_time') and cleaned['end_time'] <= cleaned['duty_time']:
                self.add_error('end_time', 'End time must be later than the start time.')
            if cleaned.get('procedure_role') == ClinicalLog.ProcedureRole.OTHER and not cleaned.get('role_details'):
                self.add_error('role_details', 'Specify the operating role.')
        else:
            cleaned['operation_type'] = ''
            cleaned['procedure_role'] = ''
            cleaned['role_details'] = ''
            cleaned['end_time'] = None
        if case_type == 'Other' and not cleaned.get('procedure_details'):
            self.add_error('procedure_details', 'Enter the specific procedure performed.')
        if case_type != 'Other':
            cleaned['procedure_details'] = ''
        return cleaned
