"""Tests of PATCH /api/orders/{id}/."""

# 2. Third-party
from django.urls import reverse
from rest_framework.test import APITestCase

# 3. Local
from offers_app.tests.helpers import create_user

from .helpers import create_order, create_order_setup


class OrderStatusTests(APITestCase):
    """The business user of an order changes its status."""

    def setUp(self):
        create_order_setup(self)
        self.order = create_order(self.customer, self.business)
        self.client.force_authenticate(self.business)

    def patch(self, data, order_id=None):
        url = reverse('order-detail', args=[order_id or self.order.id])
        return self.client.patch(url, data, format='json')

    def test_status_can_be_changed(self):
        response = self.patch({'status': 'completed'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['status'], 'completed')
        self.assertEqual(response.data['title'], 'Logo')

    def test_invalid_requests_are_rejected(self):
        invalid = (
            {}, {'status': 'done'}, {'price': 1},
            {'status': 'completed', 'title': 'New'},
        )
        for data in invalid:
            self.assertEqual(self.patch(data).status_code, 400)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, 'in_progress')

    def test_customer_cannot_change_the_status(self):
        self.client.force_authenticate(self.customer)
        response = self.patch({'status': 'completed'})
        self.assertEqual(response.status_code, 403)

    def test_other_business_user_cannot_change_the_status(self):
        self.client.force_authenticate(create_user('rival'))
        response = self.patch({'status': 'completed'})
        self.assertEqual(response.status_code, 403)

    def test_unknown_order_is_not_found(self):
        response = self.patch({'status': 'completed'}, 9999)
        self.assertEqual(response.status_code, 404)

    def test_login_is_required(self):
        self.client.force_authenticate(None)
        response = self.patch({'status': 'completed'})
        self.assertEqual(response.status_code, 401)
