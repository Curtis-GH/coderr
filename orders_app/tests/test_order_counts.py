"""Tests of the two order count endpoints."""

# 2. Third-party
from django.urls import reverse
from rest_framework.test import APITestCase

# 3. Local
from .helpers import create_order, create_order_setup


class OrderCountTests(APITestCase):
    """Running and completed orders of a business user."""

    def setUp(self):
        create_order_setup(self)
        for status in ('in_progress', 'in_progress', 'completed', 'cancelled'):
            create_order(self.customer, self.business, status=status)
        self.client.force_authenticate(self.customer)

    def get(self, name, user_id):
        return self.client.get(reverse(name, args=[user_id]))

    def test_running_orders_are_counted(self):
        response = self.get('order-count', self.business.id)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {'order_count': 2})

    def test_completed_orders_are_counted(self):
        response = self.get('completed-order-count', self.business.id)
        self.assertEqual(response.data, {'completed_order_count': 1})

    def test_only_business_users_are_found(self):
        for name in ('order-count', 'completed-order-count'):
            for user_id in (self.customer.id, 9999):
                self.assertEqual(self.get(name, user_id).status_code, 404)

    def test_login_is_required(self):
        self.client.force_authenticate(None)
        for name in ('order-count', 'completed-order-count'):
            response = self.get(name, self.business.id)
            self.assertEqual(response.status_code, 401)
