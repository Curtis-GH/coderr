"""Tests of POST /api/login/."""

# 2. Third-party
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase


class LoginTests(APITestCase):
    """Success and error cases of the login."""

    def setUp(self):
        """Creates the data every test needs."""
        self.url = reverse('login')
        self.user = User.objects.create_user(
            username='max', email='max@mail.de', password='examplePassword'
        )

    def post(self, password='examplePassword'):
        """Sends a login request for the test user."""
        data = {'username': 'max', 'password': password}
        return self.client.post(self.url, data)

    def test_login_returns_token_and_user_data(self):
        """Login returns token and user data."""
        response = self.post()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {
            'token': self.user.auth_token.key,
            'username': 'max',
            'email': 'max@mail.de',
            'user_id': self.user.id,
        })

    def test_login_twice_keeps_the_token(self):
        """Login twice keeps the token."""
        self.assertEqual(self.post().data['token'], self.post().data['token'])

    def test_wrong_password_returns_400(self):
        """Wrong password returns 400."""
        self.assertEqual(self.post('wrong').status_code, 400)

    def test_missing_fields_return_400(self):
        """Missing fields return 400."""
        response = self.client.post(self.url, {})
        self.assertEqual(response.status_code, 400)
