"""Tests of POST /api/registration/."""

# 2. Third-party
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase


class RegistrationTests(APITestCase):
    """Success and error cases of the registration."""

    def setUp(self):
        """Creates the data every test needs."""
        self.url = reverse('registration')
        self.data = {
            'username': 'exampleUsername',
            'email': 'example@mail.de',
            'password': 'examplePassword',
            'repeated_password': 'examplePassword',
            'type': 'customer',
        }

    def post(self, **changes):
        """Sends the registration data with the given changes."""
        return self.client.post(self.url, {**self.data, **changes})

    def test_registration_returns_token_and_user_data(self):
        """Registration returns token and user data."""
        response = self.post()
        user = User.objects.get()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data, {
            'token': user.auth_token.key,
            'username': 'exampleUsername',
            'email': 'example@mail.de',
            'user_id': user.id,
        })

    def test_registration_creates_profile_and_hashes_password(self):
        """Registration creates profile and hashes password."""
        self.post(type='business')
        user = User.objects.get()
        self.assertEqual(user.profile.type, 'business')
        self.assertTrue(user.check_password('examplePassword'))

    def test_invalid_data_returns_400(self):
        """Invalid data returns 400."""
        cases = [
            {'repeated_password': 'other'},
            {'type': 'admin'},
            {'email': ''},
            {'email': 'not-an-email'},
            {'username': ''},
        ]
        for changes in cases:
            with self.subTest(changes=changes):
                self.assertEqual(self.post(**changes).status_code, 400)
        self.assertFalse(User.objects.exists())

    def test_taken_username_or_email_returns_400(self):
        """Taken username or email returns 400."""
        self.post()
        same_name = self.post(email='new@mail.de')
        same_email = self.post(username='new', email='EXAMPLE@mail.de')
        self.assertEqual(same_name.status_code, 400)
        self.assertEqual(same_email.status_code, 400)

    def test_outdated_token_does_not_block_registration(self):
        """Outdated token does not block registration."""
        self.client.credentials(HTTP_AUTHORIZATION='Token outdated')
        self.assertEqual(self.post().status_code, 201)
