from datetime import datetime, timezone as datetime_timezone
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class DashboardAccessTests(TestCase):
    def test_landing_page_is_public_and_describes_giya(self):
        response = self.client.get(reverse('landing'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Keep your studies and clinical journey in sync.')
        self.assertContains(response, reverse('accounts:register'))

    def test_signed_in_user_visiting_landing_page_is_sent_to_dashboard(self):
        user = get_user_model().objects.create_user(
            username='giya@example.com',
            email='giya@example.com',
            first_name='Giya',
            last_name='User',
            password='StrongPass!234',
        )
        self.client.force_login(user)

        response = self.client.get(reverse('landing'))

        self.assertRedirects(response, reverse('dashboard:home'))

    def test_dashboard_requires_login_and_redirects_back(self):
        dashboard_url = reverse('dashboard:home')
        self.assertEqual(dashboard_url, '/dashboard/')
        response = self.client.get(dashboard_url)

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={dashboard_url}",
        )

    def test_signed_in_user_can_open_dashboard(self):
        user = get_user_model().objects.create_user(
            username='giya@example.com',
            email='giya@example.com',
            first_name='Giya',
            last_name='User',
            password='StrongPass!234',
        )
        self.client.force_login(user)

        response = self.client.get(reverse('dashboard:home'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['user'], user)
        self.assertContains(response, 'No upcoming deadlines.')
        self.assertNotContains(response, 'Add a task')
        section_order = [
            response.content.index(b'<h2>Upcoming classes</h2>'),
            response.content.index(b'<h2>Tasks & deadlines</h2>'),
            response.content.index(b'<h2>Clinical Cases</h2>'),
            response.content.index(b'<h2>Budget overview</h2>'),
            response.content.index(b'<h2>Recent expenses</h2>'),
        ]
        self.assertEqual(section_order, sorted(section_order))

    def test_dashboard_greeting_uses_local_time_of_day(self):
        user = get_user_model().objects.create_user(
            username='giya@example.com',
            email='giya@example.com',
            first_name='Giya',
            last_name='User',
            password='StrongPass!234',
        )
        self.client.force_login(user)

        greetings = (
            (5, 'Good morning'),
            (11, 'Good morning'),
            (12, 'Good afternoon'),
            (17, 'Good afternoon'),
            (18, 'Good evening'),
            (4, 'Good evening'),
        )
        with patch('dashboard.views.timezone.localtime') as localtime:
            for hour, greeting in greetings:
                with self.subTest(hour=hour):
                    localtime.return_value = datetime(
                        2026, 12, 3, hour, tzinfo=datetime_timezone.utc,
                    )
                    response = self.client.get(reverse('dashboard:home'))
                    self.assertContains(
                        response,
                        f'<h1>{greeting}, Giya</h1>',
                        html=True,
                    )
        self.assertContains(response, 'Here’s your overview for today.')


class StaffUserManagementTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.staff = user_model.objects.create_user(
            username='staff-user',
            email='staff@example.com',
            password='StrongPass!234',
            is_staff=True,
        )
        self.account = user_model.objects.create_user(
            username='managed-user',
            email='managed@example.com',
            password='StrongPass!234',
        )

    def test_user_management_requires_staff_access(self):
        response = self.client.get(reverse('dashboard:manage_users'))
        self.assertEqual(response.status_code, 302)

        self.client.force_login(self.account)
        response = self.client.get(reverse('dashboard:manage_users'))
        self.assertEqual(response.status_code, 403)

    def test_staff_can_list_and_update_accounts_in_giya(self):
        self.client.force_login(self.staff)

        response = self.client.get(reverse('dashboard:manage_users'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Manage all users')
        self.assertContains(response, 'managed-user')

        response = self.client.post(
            reverse('dashboard:edit_user', args=[self.account.pk]),
            {
                'username': 'updated-user',
                'first_name': 'Updated',
                'last_name': 'Account',
                'email': 'updated@example.com',
                'is_active': 'on',
            },
        )
        self.assertRedirects(response, reverse('dashboard:manage_users'))

        self.account.refresh_from_db()
        self.assertEqual(self.account.username, 'updated-user')
        self.assertEqual(self.account.email, 'updated@example.com')
        self.assertFalse(self.account.is_staff)
        self.assertTrue(self.account.is_active)

    def test_staff_cannot_demote_or_deactivate_themselves(self):
        self.client.force_login(self.staff)

        response = self.client.post(
            reverse('dashboard:edit_user', args=[self.staff.pk]),
            {
                'username': self.staff.username,
                'first_name': self.staff.first_name,
                'last_name': self.staff.last_name,
                'email': self.staff.email,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'You cannot deactivate your own account.')
        self.assertContains(response, 'You cannot remove your own admin access.')
        self.staff.refresh_from_db()
        self.assertTrue(self.staff.is_staff)

    def test_non_superuser_staff_cannot_edit_superuser_accounts(self):
        superuser = get_user_model().objects.create_superuser(
            username='root-user',
            email='root@example.com',
            password='StrongPass!234',
        )
        self.client.force_login(self.staff)

        response = self.client.get(
            reverse('dashboard:edit_user', args=[superuser.pk]),
        )

        self.assertEqual(response.status_code, 404)
