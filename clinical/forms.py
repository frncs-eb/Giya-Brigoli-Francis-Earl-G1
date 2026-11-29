from django import forms

from .models import ClinicalLog
from .suggestions import CASES_BY_AREA


class ClinicalLogForm(forms.ModelForm):
    para = forms.IntegerField(label='Labors / births (P)', required=False, min_value=0)
    procedure_details = forms.CharField(label='Specify the procedure', required=False, max_length=100)

    class Meta:
        model = ClinicalLog
        fields = ['patient_initials', 'hospital_number', 'hospital', 'duty_date', 'duty_time', 'area', 'para', 'case_type', 'procedure_details']
        widgets = {
            'duty_date': forms.DateInput(attrs={'type': 'date'}),
            'duty_time': forms.TimeInput(attrs={'type': 'time'}),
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
        self.fields['case_type'].label = 'Procedure performed' if selected_area == ClinicalLog.Area.OR else 'Case / delivery type'
        self.fields['para'].widget.attrs['placeholder'] = 'e.g. 1'
        self.fields['procedure_details'].widget.attrs['placeholder'] = 'Enter the specific procedure'

    def clean(self):
        cleaned = super().clean()
        area = cleaned.get('area')
        case_type = cleaned.get('case_type')
        if area and case_type not in CASES_BY_AREA.get(area, []):
            self.add_error('case_type', 'Choose a case from the selected OR or DR list.')
        if area == ClinicalLog.Area.OR:
            cleaned['para'] = None
            if case_type == 'Other' and not cleaned.get('procedure_details'):
                self.add_error('procedure_details', 'Enter the specific procedure performed.')
        else:
            cleaned['procedure_details'] = ''
        return cleaned
