"""Tests of GET and POST /api/reviews/."""

# 2. Third-party
from django.urls import reverse
from rest_framework.test import APITestCase

# 3. Local
from offers_app.tests.helpers import create_user
from reviews_app.models import Review

from .helpers import create_review

REVIEW_FIELDS = {
    'id', 'business_user', 'reviewer', 'rating', 'description',
    'created_at', 'updated_at',
}


class ReviewListTests(APITestCase):
    """Logged in users read, filter and order reviews."""

    def setUp(self):
        """Creates the data every test needs."""
        self.customer = create_user('customer', 'customer')
        self.other = create_user('other', 'customer')
        self.first = create_user('first')
        self.second = create_user('second')
        self.low = create_review(self.customer, self.first, 2)
        self.high = create_review(self.other, self.second, 5)
        self.client.force_authenticate(self.customer)

    def ids(self, **params):
        """Returns the ids of the listed reviews."""
        response = self.client.get(reverse('review-list'), params)
        self.assertEqual(response.status_code, 200)
        return [review['id'] for review in response.data]

    def test_reviews_have_the_documented_fields(self):
        """Reviews have the documented fields."""
        response = self.client.get(reverse('review-list'))
        self.assertEqual(set(response.data[0]), REVIEW_FIELDS)

    def test_filters(self):
        """Filters."""
        self.assertEqual(
            self.ids(business_user_id=self.first.id), [self.low.id]
        )
        self.assertEqual(self.ids(reviewer_id=self.other.id), [self.high.id])

    def test_ordering(self):
        """Ordering."""
        both = [self.low.id, self.high.id]
        self.assertEqual(self.ids(ordering='rating'), both)
        self.assertEqual(self.ids(ordering='-rating'), both[::-1])
        self.assertEqual(self.ids(ordering='updated_at'), both)

    def test_blank_parameters_are_ignored(self):
        """Blank parameters are ignored."""
        found = self.ids(business_user_id='', reviewer_id='', ordering='')
        self.assertEqual(len(found), 2)

    def test_invalid_parameters_are_rejected(self):
        """Invalid parameters are rejected."""
        for params in ({'reviewer_id': 'abc'}, {'ordering': 'id'}):
            response = self.client.get(reverse('review-list'), params)
            self.assertEqual(response.status_code, 400)

    def test_login_is_required(self):
        """Login is required."""
        self.client.force_authenticate(None)
        response = self.client.get(reverse('review-list'))
        self.assertEqual(response.status_code, 401)

    def test_review_has_a_readable_name(self):
        """Review has a readable name."""
        self.assertEqual(str(self.low), 'customer -> first: 2')


class ReviewCreateTests(APITestCase):
    """Customers rate business users once."""

    def setUp(self):
        """Creates the data every test needs."""
        self.customer = create_user('customer', 'customer')
        self.business = create_user('business')
        self.client.force_authenticate(self.customer)

    def post(self, **changes):
        """Sends a POST request to the endpoint."""
        data = {
            'business_user': self.business.id, 'rating': 4,
            'description': 'Great',
        }
        return self.client.post(
            reverse('review-list'), {**data, **changes}, format='json'
        )

    def test_customer_creates_a_review(self):
        """Customer creates a review."""
        response = self.post(reviewer=self.business.id)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(set(response.data), REVIEW_FIELDS)
        self.assertEqual(response.data['reviewer'], self.customer.id)

    def test_second_review_is_forbidden(self):
        """Second review is forbidden."""
        self.post()
        response = self.post(rating=1)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Review.objects.get().rating, 4)

    def test_invalid_data_is_rejected(self):
        """Invalid data is rejected."""
        invalid = (
            {'rating': 0}, {'rating': 6}, {'description': ''},
            {'business_user': 9999}, {'business_user': self.customer.id},
        )
        for changes in invalid:
            self.assertEqual(self.post(**changes).status_code, 400)

    def test_business_user_cannot_review(self):
        """Business user cannot review."""
        self.client.force_authenticate(self.business)
        self.assertEqual(self.post().status_code, 403)

    def test_login_is_required(self):
        """Login is required."""
        self.client.force_authenticate(None)
        self.assertEqual(self.post().status_code, 401)
