"""Tests of the create_demo_data command."""

# 1. Standard library
from io import StringIO

# 2. Third-party
from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase

# 3. Local
from offers_app.models import Offer, OfferDetail
from orders_app.models import Order
from reviews_app.models import Review


class DemoDataTests(TestCase):
    """The command fills the database exactly once."""

    def test_running_twice_creates_no_duplicates(self):
        """Running twice creates no duplicates."""
        for _ in range(2):
            call_command('create_demo_data', stdout=StringIO())
        self.assertEqual(Offer.objects.count(), 8)
        self.assertEqual(OfferDetail.objects.count(), 24)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(Review.objects.count(), 2)
        self.assertFalse(
            User.objects.get(username='demo_studio').has_usable_password()
        )
