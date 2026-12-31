"""Tests of GET /api/base-info/."""

# 2. Third-party
from django.urls import reverse
from rest_framework.test import APITestCase

# 3. Local
from offers_app.tests.helpers import create_offer, create_user
from reviews_app.tests.helpers import create_review


class BaseInfoTests(APITestCase):
    """The public statistics of the platform."""

    def get(self):
        """Calls the endpoint and returns the result."""
        response = self.client.get(reverse('base-info'))
        self.assertEqual(response.status_code, 200)
        return response.data

    def test_empty_platform(self):
        """Empty platform."""
        self.assertEqual(self.get(), {
            'review_count': 0, 'average_rating': 0,
            'business_profile_count': 0, 'offer_count': 0,
        })

    def test_counts_and_rounded_average(self):
        """Counts and rounded average."""
        business = create_user('business')
        create_offer(business)
        for number, rating in enumerate((5, 4, 4)):
            customer = create_user(f'customer{number}', 'customer')
            create_review(customer, business, rating)
        self.assertEqual(self.get(), {
            'review_count': 3, 'average_rating': 4.3,
            'business_profile_count': 1, 'offer_count': 1,
        })

    def test_invalid_token_does_not_block_the_public_page(self):
        """Invalid token does not block the public page."""
        self.client.credentials(HTTP_AUTHORIZATION='Token invalid')
        self.get()
