"""Tests of the profile model."""

# 2. Third-party
from django.contrib.auth.models import User
from django.test import TestCase

# 3. Local
from profile_app.models import UserProfile


class UserProfileTests(TestCase):
    """Representation and defaults of a profile."""

    def test_new_profile_has_empty_texts(self):
        """New profile has empty texts."""
        user = User.objects.create_user(username='max')
        profile = UserProfile.objects.create(user=user, type='business')
        self.assertEqual(str(profile), 'max (business)')
        self.assertEqual(profile.location, '')
        self.assertEqual(profile.description, '')
