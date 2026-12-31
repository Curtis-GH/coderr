"""Tests of PATCH and DELETE /api/reviews/{id}/."""

# 2. Third-party
from django.urls import reverse
from rest_framework.test import APITestCase

# 3. Local
from offers_app.tests.helpers import create_user
from reviews_app.models import Review

from .helpers import create_review


class ReviewDetailTests(APITestCase):
    """The creator changes or deletes a review."""

    def setUp(self):
        """Creates the data every test needs."""
        self.customer = create_user('customer', 'customer')
        self.business = create_user('business')
        self.review = create_review(self.customer, self.business)
        self.client.force_authenticate(self.customer)

    def url(self, review_id=None):
        """URL of one review."""
        return reverse('review-detail', args=[review_id or self.review.id])

    def patch(self, data):
        """Sends a PATCH request."""
        return self.client.patch(self.url(), data, format='json')

    def test_creator_updates_the_review(self):
        """Creator updates the review."""
        response = self.patch({'rating': 5, 'description': 'Even better'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['rating'], 5)
        self.assertEqual(response.data['reviewer'], self.customer.id)

    def test_invalid_updates_are_rejected(self):
        """Invalid updates are rejected."""
        invalid = (
            {}, {'rating': 9}, {'business_user': self.customer.id},
            {'rating': 5, 'reviewer': self.business.id},
        )
        for data in invalid:
            self.assertEqual(self.patch(data).status_code, 400)
        self.review.refresh_from_db()
        self.assertEqual(self.review.rating, 4)

    def test_creator_deletes_the_review(self):
        """Creator deletes the review."""
        response = self.client.delete(self.url())
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Review.objects.exists())

    def test_others_cannot_change_or_delete(self):
        """Others cannot change or delete."""
        self.client.force_authenticate(self.business)
        self.assertEqual(self.patch({'rating': 1}).status_code, 403)
        self.assertEqual(self.client.delete(self.url()).status_code, 403)

    def test_unknown_review_is_not_found(self):
        """Unknown review is not found."""
        response = self.client.delete(self.url(9999))
        self.assertEqual(response.status_code, 404)

    def test_login_is_required(self):
        """Login is required."""
        self.client.force_authenticate(None)
        self.assertEqual(self.patch({'rating': 1}).status_code, 401)
        self.assertEqual(self.client.delete(self.url()).status_code, 401)
