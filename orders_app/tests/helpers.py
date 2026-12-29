"""Shared test data of the order tests."""

# 3. Local
from offers_app.tests.helpers import create_offer, create_user
from orders_app.models import Order


def create_order(customer, business, **changes):
    """Stores an order between the two users."""
    data = {
        'title': 'Logo', 'revisions': 1, 'delivery_time_in_days': 3,
        'price': 50, 'features': ['Logo'], 'offer_type': 'basic',
    }
    return Order.objects.create(
        customer_user=customer, business_user=business, **{**data, **changes}
    )


def create_order_setup(test_case):
    """Adds a customer, a business user and an offer to a test case."""
    test_case.customer = create_user('customer', 'customer')
    test_case.business = create_user('business')
    test_case.offer = create_offer(test_case.business)
