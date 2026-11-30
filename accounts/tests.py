from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AccountFlowTests(TestCase):
    def test_registration_creates_user_and_signs_them_in(self):
        response = self.client.post(
            reverse('accounts:register'),
            {
                'first_name': 'Giya',
                'last_name': 'User',
                'email': 'giya@example.com',
                'password': 'StrongPass!234',
                'confirm_password': 'StrongPass!234',
            },
        )

        self.assertRedirects(response, reverse('dashboard:home'))
        self.assertTrue(get_user_model().objects.filter(email='giya@example.com').exists())
        self.assertIn('_auth_user_id', self.client.session)

    def test_login_and_logout(self):
        user = get_user_model().objects.create_user(
            username='giya@example.com',
            email='giya@example.com',
            password='StrongPass!234',
        )

        response = self.client.post(
            reverse('accounts:login'),
            {'username': user.email, 'password': 'StrongPass!234'},
        )
        self.assertRedirects(response, reverse('dashboard:home'))
        self.assertIn('_auth_user_id', self.client.session)

        response = self.client.post(reverse('accounts:logout'))
        self.assertRedirects(response, reverse('accounts:login'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_registration_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse('accounts:register'),
            {
                'first_name': 'Giya',
                'last_name': 'User',
                'email': 'giya@example.com',
                'password': 'StrongPass!234',
                'confirm_password': 'DifferentPass!234',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(get_user_model().objects.filter(email='giya@example.com').exists())

    def test_profile_update_shows_timed_account_toast(self):
        user = get_user_model().objects.create_user(
            username='giya-user',
            password='StrongPass!234',
            email='old@example.com',
        )
        self.client.force_login(user)

        response = self.client.post(
            reverse('accounts:profile'),
            {
                'username': 'giya-user',
                'first_name': 'Giya',
                'last_name': 'User',
                'email': 'new@example.com',
            },
            follow=True,
        )

        self.assertContains(response, 'Your profile has been updated.')
        self.assertContains(response, 'body:has(.dashboard-shell) .messages')
        self.assertContains(response, 'accountMessages')

    def test_password_change_shows_timed_account_toast(self):
        user = get_user_model().objects.create_user(
            username='giya-user',
            password='StrongPass!234',
        )
        self.client.force_login(user)

        response = self.client.post(
            reverse('accounts:password_change'),
            {
                'old_password': 'StrongPass!234',
                'new_password1': 'NewStrongPass!567',
                'new_password2': 'NewStrongPass!567',
            },
            follow=True,
        )

        self.assertContains(response, 'Your password has been updated.')
        self.assertContains(response, 'body:has(.dashboard-shell) .messages')
        user.refresh_from_db()
        self.assertTrue(user.check_password('NewStrongPass!567'))
