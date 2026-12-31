"""Tests of a single offer and a single package."""

# 1. Standard library
import shutil
import tempfile
from io import BytesIO

# 2. Third-party
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from PIL import Image
from rest_framework.test import APITestCase

# 3. Local
from offers_app.models import Offer

from .helpers import create_offer, create_user, detail_data

MEDIA_ROOT = tempfile.mkdtemp()


def make_image():
    """Returns a small valid png file."""
    buffer = BytesIO()
    Image.new('RGB', (1, 1)).save(buffer, 'PNG')
    return SimpleUploadedFile('a.png', buffer.getvalue(), 'image/png')


class OfferTestCase(APITestCase):
    """One offer of a logged in business user."""

    def setUp(self):
        """Creates the data every test needs."""
        self.owner = create_user('max')
        self.offer = create_offer(self.owner)
        self.url = reverse('offer-detail', args=[self.offer.id])
        self.client.force_authenticate(self.owner)


class OfferReadTests(OfferTestCase):
    """GET of an offer and of a package."""

    def test_offer_has_absolute_detail_links(self):
        """Offer has absolute detail links."""
        response = self.client.get(self.url)
        first = response.data['details'][0]
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('user_details', response.data)
        self.assertEqual(response.data['min_price'], 100)
        self.assertEqual(
            first['url'],
            f'http://testserver/api/offerdetails/{first["id"]}/',
        )

    def test_package(self):
        """Package."""
        detail = self.offer.details.first()
        url = reverse('offerdetail-detail', args=[detail.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['offer_type'], 'basic')
        self.assertEqual(response.data['features'], ['Logo'])
        self.assertEqual(str(detail), 'Design - basic')

    def test_anonymous_gets_401(self):
        """Anonymous gets 401."""
        self.client.force_authenticate(None)
        detail = self.offer.details.first()
        url = reverse('offerdetail-detail', args=[detail.id])
        self.assertEqual(self.client.get(self.url).status_code, 401)
        self.assertEqual(self.client.get(url).status_code, 401)

    def test_unknown_ids_give_404(self):
        """Unknown ids give 404."""
        for name in ['offer-detail', 'offerdetail-detail']:
            with self.subTest(name=name):
                url = reverse(name, args=[999])
                self.assertEqual(self.client.get(url).status_code, 404)


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class OfferChangeTests(OfferTestCase):
    """PATCH and DELETE."""

    @classmethod
    def tearDownClass(cls):
        """Removes the uploaded test files."""
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def patch(self, data, data_format='json'):
        """Sends a PATCH for the offer."""
        return self.client.patch(self.url, data, format=data_format)

    def test_patch_changes_only_given_values(self):
        """Patch changes only given values."""
        ids = [item.id for item in self.offer.details.all()]
        data = {'title': 'New', 'details': [detail_data('basic', 120)]}
        response = self.patch(data)
        details = response.data['details']
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['title'], 'New')
        self.assertEqual(response.data['description'], 'A package')
        self.assertEqual([item['id'] for item in details], ids)
        self.assertEqual([item['price'] for item in details], [120, 200, 300])

    def test_image_upload_keeps_the_details(self):
        """Image upload keeps the details."""
        response = self.patch({'image': make_image()}, 'multipart')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['image'].startswith('http://'))
        self.assertEqual(len(response.data['details']), 3)

    def test_invalid_patch_gives_400(self):
        """Invalid patch gives 400."""
        cases = [[{'price': 1}], [{'offer_type': 'gold'}]]
        for details in cases:
            with self.subTest(details=details):
                response = self.patch({'details': details})
                self.assertEqual(response.status_code, 400)

    def test_missing_package_gives_400_and_saves_nothing(self):
        """Missing package gives 400 and saves nothing."""
        self.offer.details.filter(offer_type='premium').delete()
        data = {'details': [
            detail_data('basic', 1), detail_data('premium', 1),
        ]}
        self.assertEqual(self.patch(data).status_code, 400)
        self.assertEqual(self.offer.details.first().price, 100)

    def test_only_owner_may_change_or_delete(self):
        """Only owner may change or delete."""
        self.client.force_authenticate(create_user('eva'))
        self.assertEqual(self.patch({'title': 'x'}).status_code, 403)
        self.assertEqual(self.client.delete(self.url).status_code, 403)

    def test_owner_deletes_offer(self):
        """Owner deletes offer."""
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Offer.objects.exists())
        self.assertEqual(str(self.offer), 'Design')
