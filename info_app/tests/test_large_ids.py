"""Oversized ids must be answered with a client error, not a crash."""

# 2. Third-party
from rest_framework.test import APITestCase

# 3. Local
from offers_app.tests.helpers import create_user

HUGE = '9' * 30


class LargeIdTests(APITestCase):
    """Numbers the database cannot hold."""

    def setUp(self):
        """Logs a user in."""
        self.client.force_authenticate(create_user('business'))

    def test_path_ids_are_not_found(self):
        """Too long ids in the path give a 404."""
        for path in ('profile', 'order-count', 'completed-order-count'):
            response = self.client.get(f'/api/{path}/{HUGE}/')
            self.assertEqual(response.status_code, 404)

    def test_query_ids_are_rejected(self):
        """Too large ids in the query give a 400."""
        for query in (
            f'offers/?creator_id={HUGE}',
            f'reviews/?business_user_id={HUGE}',
            f'reviews/?reviewer_id={HUGE}',
        ):
            response = self.client.get(f'/api/{query}')
            self.assertEqual(response.status_code, 400)
