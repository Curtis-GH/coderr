"""Tests of PATCH /api/profile/{pk}/."""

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
from .helpers import create_profile

MEDIA_ROOT = tempfile.mkdtemp()


def make_image():
    """Returns a small valid png file."""
    buffer = BytesIO()
    Image.new('RGB', (1, 1)).save(buffer, 'PNG')
    return SimpleUploadedFile('me.png', buffer.getvalue(), 'image/png')


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class ProfileUpdateTests(APITestCase):
    """Changing the own profile."""

    @classmethod
    def tearDownClass(cls):
        """Removes the uploaded test files."""
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        """Creates the data every test needs."""
        self.profile = create_profile('max', 'business')
        self.other = create_profile('jane', 'customer').user
        self.url = reverse('profile-detail', args=[self.profile.user_id])
        self.client.force_authenticate(self.profile.user)

    def patch(self, data):
        """Sends the data as multipart, like the frontend does."""
        return self.client.patch(self.url, data, format='multipart')

    def test_owner_updates_user_and_profile_fields(self):
        """Owner updates user and profile fields."""
        response = self.patch({
            'first_name': 'Max', 'location': 'Berlin',
            'email': 'new@mail.de', 'type': 'customer',
        })
        self.profile.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['first_name'], 'Max')
        self.assertEqual(self.profile.user.email, 'new@mail.de')
        self.assertEqual(self.profile.location, 'Berlin')
        self.assertEqual(self.profile.type, 'business')
        self.assertIsNone(self.profile.uploaded_at)

    def test_upload_returns_full_url_and_sets_timestamp(self):
        """Upload returns full url and sets timestamp."""
        response = self.patch({'file': make_image()})
        self.profile.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['file'].startswith('http://'))
        self.assertIsNotNone(self.profile.uploaded_at)

    def test_invalid_data_gets_400(self):
        """Invalid data gets 400."""
        text_file = SimpleUploadedFile('a.txt', b'no image')
        cases = [
            {'email': 'jane@mail.de'},
            {'email': 'broken'},
            {'file': text_file},
        ]
        for data in cases:
            with self.subTest(data=data):
                self.assertEqual(self.patch(data).status_code, 400)

    def test_other_user_gets_403(self):
        """Other user gets 403."""
        self.client.force_authenticate(self.other)
        self.assertEqual(self.patch({'tel': '1'}).status_code, 403)

    def test_anonymous_gets_401(self):
        """Anonymous gets 401."""
        self.client.force_authenticate(None)
        self.assertEqual(self.patch({'tel': '1'}).status_code, 401)

    def test_put_is_not_allowed(self):
        """Put is not allowed."""
        self.assertEqual(self.client.put(self.url, {}).status_code, 405)
