"""Tests of GET /api/profile/{pk}/."""

# 2. Third-party
from django.urls import reverse
from rest_framework.test import APITestCase

# 3. Local
from .helpers import create_profile


class ProfileDetailTests(APITestCase):
    """Reading a single profile."""

    def setUp(self):
        """Creates the data every test needs."""
        self.owner = create_profile('max', 'business').user
        self.other = create_profile('jane', 'customer').user
        self.url = reverse('profile-detail', args=[self.owner.id])

    def test_any_authenticated_user_can_read(self):
        """Any authenticated user can read."""
        self.client.force_authenticate(self.other)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.data), [
            'user', 'username', 'first_name', 'last_name', 'file',
            'location', 'tel', 'description', 'working_hours', 'type',
            'email', 'created_at',
        ])
        self.assertEqual(response.data['user'], self.owner.id)
        self.assertEqual(response.data['first_name'], '')
        self.assertEqual(response.data['location'], '')

    def test_anonymous_gets_401(self):
        """Anonymous gets 401."""
        self.assertEqual(self.client.get(self.url).status_code, 401)

    def test_unknown_profile_gets_404(self):
        """Unknown profile gets 404."""
        self.client.force_authenticate(self.owner)
        url = reverse('profile-detail', args=[999])
        self.assertEqual(self.client.get(url).status_code, 404)
