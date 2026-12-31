"""Tests of the create_guest_users command."""

# 1. Standard library
from io import StringIO

# 2. Third-party
from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase


class CreateGuestUsersTests(TestCase):
    """The command matches the guest logins of the frontend."""

    def test_command_can_run_twice(self):
        """Command can run twice."""
        for _ in range(2):
            call_command('create_guest_users', stdout=StringIO())
        self.assertEqual(User.objects.count(), 2)
        customer = User.objects.get(username='andrey')
        business = User.objects.get(username='kevin')
        self.assertTrue(customer.check_password('asdasd'))
        self.assertTrue(business.check_password('asdasd24'))
        self.assertEqual(customer.profile.type, 'customer')
        self.assertEqual(business.profile.type, 'business')

    def test_guests_have_names_for_the_order_lists(self):
        """Guests have names for the order lists."""
        call_command('create_guest_users', stdout=StringIO())
        self.assertEqual(
            User.objects.get(username='kevin').get_full_name(),
            'Kevin Business',
        )
