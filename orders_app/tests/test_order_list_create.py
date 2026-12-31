"""Tests of GET and POST /api/orders/."""

# 2. Third-party
from django.urls import reverse
from rest_framework.test import APITestCase

# 3. Local
from offers_app.tests.helpers import create_user
from orders_app.models import Order

from .helpers import create_order, create_order_setup

ORDER_FIELDS = {
    'id', 'customer_user', 'business_user', 'title', 'revisions',
    'delivery_time_in_days', 'price', 'features', 'offer_type', 'status',
    'created_at', 'updated_at',
}


class OrderListTests(APITestCase):
    """Users only see their own orders."""

    def setUp(self):
        """Creates the data every test needs."""
        create_order_setup(self)
        self.order = create_order(self.customer, self.business)

    def list_as(self, user):
        """Lists the orders as the given user."""
        self.client.force_authenticate(user)
        return self.client.get(reverse('order-list'))

    def test_customer_and_business_see_the_order(self):
        """Customer and business see the order."""
        for user in (self.customer, self.business):
            response = self.list_as(user)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data[0]['id'], self.order.id)
            self.assertEqual(set(response.data[0]), ORDER_FIELDS)

    def test_other_users_get_an_empty_list(self):
        """Other users get an empty list."""
        response = self.list_as(create_user('stranger', 'customer'))
        self.assertEqual(response.data, [])

    def test_login_is_required(self):
        """Login is required."""
        response = self.client.get(reverse('order-list'))
        self.assertEqual(response.status_code, 401)

    def test_order_has_a_readable_name(self):
        """Order has a readable name."""
        self.assertEqual(str(self.order), 'Logo (in_progress)')


class OrderCreateTests(APITestCase):
    """Customers order a package of an offer."""

    def setUp(self):
        """Creates the data every test needs."""
        create_order_setup(self)
        self.detail = self.offer.details.first()
        self.client.force_authenticate(self.customer)

    def post(self, data):
        """Sends a POST request to the endpoint."""
        return self.client.post(reverse('order-list'), data, format='json')

    def test_order_copies_the_package(self):
        """Order copies the package."""
        response = self.post({'offer_detail_id': self.detail.id})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(set(response.data), ORDER_FIELDS)
        self.assertEqual(response.data['customer_user'], self.customer.id)
        self.assertEqual(response.data['business_user'], self.business.id)
        self.assertEqual(response.data['title'], self.detail.title)
        self.assertEqual(response.data['status'], 'in_progress')

    def test_order_survives_the_deletion_of_the_offer(self):
        """Order survives the deletion of the offer."""
        self.post({'offer_detail_id': self.detail.id})
        self.offer.delete()
        self.assertEqual(Order.objects.count(), 1)

    def test_missing_or_invalid_id_is_rejected(self):
        """Missing or invalid id is rejected."""
        for data in ({}, {'offer_detail_id': 'abc'}, {'offer_detail_id': 0}):
            self.assertEqual(self.post(data).status_code, 400)

    def test_unknown_package_is_not_found(self):
        """Unknown package is not found."""
        response = self.post({'offer_detail_id': 9999})
        self.assertEqual(response.status_code, 404)

    def test_business_user_cannot_order(self):
        """Business user cannot order."""
        self.client.force_authenticate(self.business)
        response = self.post({'offer_detail_id': self.detail.id})
        self.assertEqual(response.status_code, 403)

    def test_login_is_required(self):
        """Login is required."""
        self.client.force_authenticate(None)
        response = self.post({'offer_detail_id': self.detail.id})
        self.assertEqual(response.status_code, 401)
