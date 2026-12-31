"""Tests of the offer data as edited in the admin panel."""

# 2. Third-party
from django.test import TestCase

# 3. Local
from .helpers import create_offer, create_user


class OfferDetailValidationTests(TestCase):
    """A package without features can still be saved."""

    def test_empty_feature_list_is_valid(self):
        """The API accepts an empty list, so the admin must do so too."""
        detail = create_offer(create_user('business')).details.first()
        detail.features = []
        detail.full_clean()
