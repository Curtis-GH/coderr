"""Tests of GET /api/offers/."""

# 2. Third-party
from django.urls import reverse
from rest_framework.test import APITestCase

# 3. Local
from .helpers import create_offer, create_user


class OfferListTests(APITestCase):
    """Public list with filters, search, ordering and pagination."""

    def setUp(self):
        """Creates the data every test needs."""
        self.max = create_user('max')
        self.eva = create_user('eva')
        self.logo = create_offer(self.max, 'Logo', price=50, days=3)
        self.web = create_offer(self.eva, 'Website', price=300, days=14)
        self.url = reverse('offer-list')

    def titles(self, query=''):
        """Titles returned for the query string."""
        response = self.client.get(f'{self.url}?{query}')
        self.assertEqual(response.status_code, 200)
        return [offer['title'] for offer in response.data['results']]

    def test_public_list_has_documented_fields(self):
        """Public list has documented fields."""
        response = self.client.get(self.url)
        offer = response.data['results'][1]
        self.assertEqual(response.data['count'], 2)
        self.assertEqual(offer['min_price'], 50)
        self.assertEqual(offer['min_delivery_time'], 3)
        self.assertEqual(offer['user_details']['username'], 'max')
        first = offer['details'][0]
        self.assertEqual(first['url'], f'/offerdetails/{first["id"]}/')

    def test_filters_and_search(self):
        """Filters and search."""
        cases = {
            f'creator_id={self.max.id}': ['Logo'],
            'min_price=100': ['Website'],
            'max_delivery_time=3': ['Logo'],
            'search=webs': ['Website'],
            'search=package': ['Website', 'Logo'],
        }
        for query, expected in cases.items():
            with self.subTest(query=query):
                self.assertEqual(self.titles(query), expected)

    def test_ordering(self):
        """Ordering."""
        self.assertEqual(self.titles('ordering=min_price')[0], 'Logo')
        self.assertEqual(self.titles('ordering=-min_price')[0], 'Website')
        self.assertEqual(self.titles('ordering=updated_at')[0], 'Logo')

    def test_empty_parameters_of_the_frontend_are_ignored(self):
        """Empty parameters of the frontend are ignored."""
        query = 'creator_id=&search=&ordering=&page=1&max_delivery_time='
        self.assertEqual(len(self.titles(query)), 2)
        self.assertEqual(len(self.titles('search=%20')), 2)

    def test_invalid_parameters_give_400(self):
        """Invalid parameters give 400."""
        for query in ['creator_id=a', 'min_price=x', 'ordering=title']:
            with self.subTest(query=query):
                response = self.client.get(f'{self.url}?{query}')
                self.assertEqual(response.status_code, 400)

    def test_six_offers_per_page(self):
        """Six offers per page."""
        for number in range(5):
            create_offer(self.max, f'Offer {number}')
        self.assertEqual(len(self.titles()), 6)
        self.assertEqual(len(self.titles('page=2')), 1)
        self.assertEqual(len(self.titles('page_size=2')), 2)
