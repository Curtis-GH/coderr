"""Tests of POST /api/offers/."""

# 2. Third-party
from django.urls import reverse
from rest_framework.test import APITestCase

# 3. Local
from offers_app.models import Offer

from .helpers import create_user, detail_data, offer_data


class OfferCreateTests(APITestCase):
    """Only business users create offers with three packages."""

    def setUp(self):
        """Creates the data every test needs."""
        self.business = create_user('max')
        self.url = reverse('offer-list')

    def post(self, data, user=None):
        """Creates an offer as the given or the business user."""
        self.client.force_authenticate(user or self.business)
        return self.client.post(self.url, data, format='json')

    def test_business_user_creates_offer(self):
        """Business user creates offer."""
        response = self.post(offer_data())
        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            list(response.data),
            ['id', 'title', 'image', 'description', 'details'],
        )
        self.assertEqual(len(response.data['details']), 3)
        self.assertEqual(response.data['details'][0]['price'], 100)
        self.assertEqual(Offer.objects.get().user, self.business)

    def test_incomplete_details_give_400(self):
        """Incomplete details give 400."""
        basic = detail_data('basic')
        cases = [[], [basic], [basic, basic, basic]]
        for details in cases:
            with self.subTest(count=len(details)):
                response = self.post(offer_data(details=details))
                self.assertEqual(response.status_code, 400)
        self.assertFalse(Offer.objects.exists())

    def test_customer_gets_403(self):
        """Customer gets 403."""
        customer = create_user('jane', 'customer')
        response = self.post(offer_data(), customer)
        self.assertEqual(response.status_code, 403)

    def test_anonymous_gets_401(self):
        """Anonymous gets 401."""
        response = self.client.post(self.url, offer_data(), format='json')
        self.assertEqual(response.status_code, 401)
