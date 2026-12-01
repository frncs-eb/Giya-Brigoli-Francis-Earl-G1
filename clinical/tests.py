from datetime import date, time

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .forms import ClinicalLogForm
from .models import ClinicalLog


class ClinicalLogTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='student', password='pass')

    def test_case_dropdown_depends_on_area(self):
        or_form = ClinicalLogForm(initial={'area': ClinicalLog.Area.OR})
        dr_form = ClinicalLogForm(initial={'area': ClinicalLog.Area.DR})
        self.assertEqual(list(or_form.fields['area'].choices), [('', 'Choose area'), ('OR', 'OR'), ('DR', 'DR'), ('OTHER', 'Other')])
        self.assertIn(('Appendectomy', 'Appendectomy'), or_form.fields['case_type'].widget.choices)
        self.assertNotIn(('Normal spontaneous vaginal delivery', 'Normal spontaneous vaginal delivery'), or_form.fields['case_type'].widget.choices)
        self.assertIn(('Normal spontaneous vaginal delivery', 'Normal spontaneous vaginal delivery'), dr_form.fields['case_type'].widget.choices)
        other_form = ClinicalLogForm(initial={'area': ClinicalLog.Area.OTHER})
        self.assertIn(('Appendectomy', 'Appendectomy'), other_form.fields['case_type'].widget.choices)
        self.assertEqual(list(or_form.fields['operation_type'].choices), [
            ('', 'Choose operation type'),
            ('MAJOR', 'Major'),
            ('MINOR', 'Minor'),
            ('OTHER', 'Other'),
        ])
        self.assertEqual(list(or_form.fields['procedure_role'].choices), [
            ('', 'Choose procedure role'),
            ('ASSIST', 'Assist'),
            ('SCRUB', 'Scrub'),
            ('CIRCULATE', 'Circulate'),
            ('OTHER', 'Other'),
        ])

    def test_other_area_requires_a_name_and_accepts_known_cases(self):
        form_data = {
            'hospital': 'General Hospital',
            'duty_date': '2026-03-02',
            'duty_time': '08:00',
            'area': ClinicalLog.Area.OTHER,
            'case_type': 'Appendectomy',
        }
        missing_area_name = ClinicalLogForm(data=form_data)
        self.assertFalse(missing_area_name.is_valid())
        self.assertIn('area_details', missing_area_name.errors)

        form_data['area_details'] = 'Pediatrics'
        valid_form = ClinicalLogForm(data=form_data)
        self.assertTrue(valid_form.is_valid(), valid_form.errors)
        clinical_log = valid_form.save(commit=False)
        clinical_log.user = self.user
        clinical_log.save()
        self.assertEqual(clinical_log.area_details, 'Pediatrics')

    def test_other_operation_type_requires_a_specification(self):
        form_data = {
            'hospital': 'General Hospital',
            'duty_date': '2026-03-02',
            'duty_time': '08:00',
            'end_time': '09:00',
            'area': ClinicalLog.Area.OR,
            'case_type': 'Appendectomy',
            'operation_type': ClinicalLog.OperationType.OTHER,
            'procedure_role': ClinicalLog.ProcedureRole.ASSIST,
        }
        form = ClinicalLogForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('operation_type_details', form.errors)

        form_data['operation_type_details'] = 'Emergency procedure'
        valid_form = ClinicalLogForm(data=form_data)
        self.assertTrue(valid_form.is_valid(), valid_form.errors)

    def test_form_requires_case_for_selected_area(self):
        form = ClinicalLogForm(data={
            'hospital': 'General Hospital', 'duty_date': '2026-03-02', 'duty_time': '08:00',
            'area': 'DR', 'case_type': 'Appendectomy',
        })
        self.assertFalse(form.is_valid())

    def test_patient_full_name_is_saved_as_initials(self):
        form = ClinicalLogForm(data={
            'patient_initials': 'Ada Byron Lovelace',
            'hospital': 'General Hospital',
            'duty_date': '2026-03-02',
            'duty_time': '08:00',
            'end_time': '09:00',
            'area': ClinicalLog.Area.OR,
            'case_type': 'Appendectomy',
            'operation_type': ClinicalLog.OperationType.MAJOR,
            'procedure_role': ClinicalLog.ProcedureRole.ASSIST,
        })

        self.assertTrue(form.is_valid(), form.errors)
        clinical_log = form.save(commit=False)
        clinical_log.user = self.user
        clinical_log.save()
        self.assertEqual(ClinicalLog.objects.get().patient_initials, 'ABL')

    def test_editing_patient_initials_field_blank_preserves_saved_initials(self):
        clinical_log = ClinicalLog.objects.create(
            user=self.user,
            hospital='General Hospital',
            patient_initials='ABL',
            duty_date=date(2026, 3, 2),
            duty_time=time(8),
            end_time=time(9),
            area=ClinicalLog.Area.OR,
            case_type='Appendectomy',
            operation_type=ClinicalLog.OperationType.MAJOR,
            procedure_role=ClinicalLog.ProcedureRole.ASSIST,
        )
        form = ClinicalLogForm(instance=clinical_log)
        self.assertEqual(form['patient_initials'].value(), '')

        form = ClinicalLogForm(data={
            'patient_initials': '',
            'hospital': 'General Hospital',
            'duty_date': '2026-03-02',
            'duty_time': '08:00',
            'end_time': '09:00',
            'area': ClinicalLog.Area.OR,
            'case_type': 'Appendectomy',
            'operation_type': ClinicalLog.OperationType.MAJOR,
            'procedure_role': ClinicalLog.ProcedureRole.ASSIST,
        }, instance=clinical_log)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        clinical_log.refresh_from_db()
        self.assertEqual(clinical_log.patient_initials, 'ABL')

    def test_log_page_requires_login_and_saves_only_for_user(self):
        url = reverse('clinical:home')
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.user)
        response = self.client.post(url, {
            'hospital': 'General Hospital', 'duty_date': '2026-03-02', 'duty_time': '08:00',
            'end_time': '09:00', 'area': 'OR', 'case_type': 'Appendectomy',
            'operation_type': 'MAJOR', 'procedure_role': 'ASSIST',
        })
        self.assertRedirects(response, url)
        log = ClinicalLog.objects.get()
        self.assertEqual(log.user, self.user)
        self.assertEqual(log.end_time, time(9))
        self.assertContains(self.client.get(url), 'General Hospital')

    def test_clinical_form_uses_centered_date_time_picker(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('clinical:home'), {'add': '1'})

        self.assertContains(response, 'name="duty_date"')
        self.assertContains(response, 'name="duty_time"')
        self.assertContains(response, 'class="clinical-date-value"')
        self.assertContains(response, 'class="clinical-time-value"')
        self.assertContains(response, 'class="clinical-end-time-value"')
        self.assertContains(response, 'data-end-time-picker')
        self.assertContains(response, 'id="id_clinical_datetime_trigger"')
        self.assertContains(response, '<dialog class="task-datetime-panel clinical-datetime-panel"')
        self.assertContains(response, 'Please select all required date and time values.')
        self.assertContains(response, 'Time ended')
        self.assertContains(response, 'Choose operation type')
        self.assertContains(response, 'Choose procedure role')
        self.assertContains(response, 'Specify operation type')
        self.assertContains(response, 'clinical-gtpalm-row')
        self.assertContains(response, 'data-start-time-label')
        self.assertContains(response, 'Time of delivery')
        self.assertContains(response, 'clinical-date-time-label')
        self.assertContains(response, 'Patient full name')
        self.assertContains(response, 'Enter patient full name')
        self.assertContains(response, "Only the patient's initials will be saved.")

    def test_successful_log_shows_timed_clinical_toast(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse('clinical:home'),
            {
                'hospital': 'General Hospital',
                'duty_date': '2026-03-02',
                'duty_time': '08:00',
                'end_time': '09:00',
                'area': 'OR',
                'case_type': 'Appendectomy',
                'operation_type': 'MAJOR',
                'procedure_role': 'ASSIST',
            },
            follow=True,
        )

        self.assertContains(response, 'Clinical case logged.')
        self.assertContains(response, 'body:has(.clinical-shell) .messages')
        self.assertContains(response, 'clinicalMessages')

    def test_delete_uses_in_app_confirmation_and_preserves_delete_action(self):
        log = ClinicalLog.objects.create(
            user=self.user,
            hospital='General Hospital',
            duty_date=date(2026, 3, 2),
            duty_time=time(8),
            area='OR',
            case_type='Appendectomy',
        )
        self.client.force_login(self.user)
        edit_url = reverse('clinical:edit', args=(log.pk,))

        response = self.client.get(edit_url)
        self.assertContains(response, '<dialog class="clinical-delete-dialog"', html=False)
        self.assertNotContains(response, 'return confirm(')

        response = self.client.post(edit_url, {'action': 'delete'}, follow=True)
        self.assertContains(response, 'Clinical case deleted.')
        self.assertFalse(ClinicalLog.objects.filter(pk=log.pk).exists())

    def test_log_list_is_user_scoped(self):
        other = get_user_model().objects.create_user(username='other', password='pass')
        ClinicalLog.objects.create(user=other, hospital='Private Hospital', duty_date=date(2026, 3, 2), duty_time=time(9), area='DR', case_type='Postpartum care')
        self.client.force_login(self.user)
        response = self.client.get(reverse('clinical:home'))
        self.assertNotContains(response, 'Private Hospital')

    def test_log_search_matches_only_hospital_name_or_number(self):
        ClinicalLog.objects.create(
            user=self.user, hospital='Cebu City Medical Center', hospital_number='53465465',
            duty_date=date(2026, 3, 2), duty_time=time(9), area='DR', case_type='Postpartum care',
        )
        ClinicalLog.objects.create(
            user=self.user, hospital='Visayas Medical Center', hospital_number='1325435',
            duty_date=date(2026, 3, 3), duty_time=time(10), area='OR', case_type='Appendectomy',
        )
        self.client.force_login(self.user)

        by_name = self.client.get(reverse('clinical:home'), {'q': 'cebu city'})
        self.assertContains(by_name, 'Cebu City Medical Center')
        self.assertNotContains(by_name, 'Visayas Medical Center')

        by_number = self.client.get(reverse('clinical:home'), {'q': '1325435'})
        self.assertContains(by_number, 'Visayas Medical Center')
        self.assertNotContains(by_number, 'Cebu City Medical Center')

        no_match = self.client.get(reverse('clinical:home'), {'q': 'unmatched'})
        self.assertContains(no_match, 'No cases match your search.')
