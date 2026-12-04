from django import forms

from .models import ClinicalLog
from .suggestions import CASES_BY_AREA


class ClinicalLogForm(forms.ModelForm):
    patient_initials = forms.CharField(
        label='Patient full name',
        required=False,
        max_length=150,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter patient full name',
            'autocomplete': 'off',
        }),
    )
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
        fields = ['patient_initials', 'hospital_number', 'hospital', 'area', 'area_details', 'case_type', 'procedure_details', 'duty_date', 'duty_time', 'end_time', 'operation_type', 'operation_type_details', 'procedure_role', 'role_details', 'gravida', 'term_count', 'preterm_count', 'abortion_count', 'living_count', 'multiple_count']
        widgets = {
            'duty_date': forms.DateInput(attrs={'type': 'hidden', 'class': 'clinical-date-value'}, format='%Y-%m-%d'),
            'duty_time': forms.TimeInput(attrs={'type': 'hidden', 'class': 'clinical-time-value'}, format='%H:%M'),
            'end_time': forms.TimeInput(attrs={'type': 'hidden', 'class': 'clinical-end-time-value'}, format='%H:%M'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['area'].choices = [('', 'Choose area')] + list(ClinicalLog.Area.choices)
        selected_area = self.data.get('area') or self.initial.get('area') or getattr(self.instance, 'area', '')
        cases = CASES_BY_AREA.get(selected_area, [])
        self.fields['case_type'].widget = forms.Select(choices=[('', 'Choose a case')] + [(case, case) for case in cases])
        self.fields['case_type'].widget.attrs['data-case-select'] = 'true'
        self.fields['operation_type'].choices = [('', 'Choose operation type')] + list(ClinicalLog.OperationType.choices)
        self.fields['procedure_role'].choices = [('', 'Choose procedure role')] + list(ClinicalLog.ProcedureRole.choices)
        self.fields['area_details'].label = 'Specify area'
        self.fields['area_details'].widget.attrs['placeholder'] = 'Enter the area'
        self.fields['patient_initials'].help_text = 'Only the patient initials will be shown in the clinical log.'
        if self.instance.pk and not self.is_bound:
            self.initial['patient_initials'] = self.instance.patient_full_name
        self.fields['hospital_number'].label = 'Hospital number'
        self.fields['hospital_number'].required = True
        self.fields['hospital'].label = 'Hospital name'
        self.fields['case_type'].label = 'Procedure performed'
        self.fields['procedure_details'].widget.attrs['placeholder'] = 'Enter the specific procedure'
        self.fields['operation_type_details'].label = 'Specify operation type'
        self.fields['operation_type_details'].widget.attrs['placeholder'] = 'Enter the operation type'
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

    def clean_patient_initials(self):
        full_name = self.cleaned_data['patient_initials'].strip()
        if not full_name:
            self._patient_full_name = self.instance.patient_full_name if self.instance.pk else ''
            return self.instance.patient_initials if self.instance.pk else ''

        self._patient_full_name = full_name
        initials = ''.join(part[0].upper() for part in full_name.split())
        max_length = self.instance._meta.get_field('patient_initials').max_length
        if len(initials) > max_length:
            raise forms.ValidationError('Enter a name with fewer parts.')
        return initials

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.patient_full_name = getattr(self, '_patient_full_name', instance.patient_full_name)
        if commit:
            instance.save()
            self.save_m2m()
        return instance

    def clean(self):
        cleaned = super().clean()
        area = cleaned.get('area')
        area_details = cleaned.get('area_details')
        case_type = cleaned.get('case_type')
        if area != ClinicalLog.Area.OTHER:
            cleaned['area_details'] = ''
        if area and case_type not in CASES_BY_AREA.get(area, []):
            self.add_error('case_type', 'Choose a case from the selected area list.')
        if area == ClinicalLog.Area.OR:
            for field_name in ('gravida', 'term_count', 'preterm_count', 'abortion_count', 'living_count', 'multiple_count'):
                cleaned[field_name] = None
            if cleaned.get('duty_time') and cleaned.get('end_time') and cleaned['end_time'] <= cleaned['duty_time']:
                self.add_error('end_time', 'End time must be later than the start time.')
            if cleaned.get('procedure_role') == ClinicalLog.ProcedureRole.OTHER and not cleaned.get('role_details'):
                self.add_error('role_details', 'Specify the operating role.')
            if cleaned.get('operation_type') == ClinicalLog.OperationType.OTHER and not cleaned.get('operation_type_details'):
                self.add_error('operation_type_details', 'Specify the operation type.')
            elif cleaned.get('operation_type') != ClinicalLog.OperationType.OTHER:
                cleaned['operation_type_details'] = ''
        else:
            cleaned['operation_type'] = ''
            cleaned['operation_type_details'] = ''
            cleaned['procedure_role'] = ''
            cleaned['role_details'] = ''
            cleaned['end_time'] = None
            if area != ClinicalLog.Area.DR:
                for field_name in ('gravida', 'term_count', 'preterm_count', 'abortion_count', 'living_count', 'multiple_count'):
                    cleaned[field_name] = None
        if case_type == 'Other' and not cleaned.get('procedure_details'):
            self.add_error('procedure_details', 'Enter the specific procedure performed.')
        if case_type != 'Other':
            cleaned['procedure_details'] = ''
        return cleaned
