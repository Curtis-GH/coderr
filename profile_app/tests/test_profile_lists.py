"""Tests of the business and customer lists."""

# 2. Third-party
from django.urls import reverse
from rest_framework.test import APITestCase

# 3. Local
from .helpers import create_profile


class ProfileListTests(APITestCase):
    """Each list contains only its own type."""

    def setUp(self):
        """Creates the data every test needs."""
        self.business = create_profile('max', 'business').user
        create_profile('jane', 'customer')

    def get_list(self, name):
        """Requests a list as authenticated user."""
        self.client.force_authenticate(self.business)
        return self.client.get(reverse(name))

    def test_business_list(self):
        """Business list."""
        response = self.get_list('business-profiles')
        self.assertEqual(response.status_code, 200)
        self.assertEqual([p['username'] for p in response.data], ['max'])
        self.assertNotIn('email', response.data[0])
        self.assertEqual(response.data[0]['tel'], '')

    def test_customer_list(self):
        """Customer list."""
        response = self.get_list('customer-profiles')
        self.assertEqual([p['username'] for p in response.data], ['jane'])
        self.assertIn('uploaded_at', response.data[0])

    def test_anonymous_gets_401(self):
        """Anonymous gets 401."""
        for name in ['business-profiles', 'customer-profiles']:
            with self.subTest(name=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 401)
