"""Shared test data of the profile tests."""

# 2. Third-party
from django.contrib.auth.models import User

# 3. Local
from profile_app.models import UserProfile


def create_profile(username, profile_type):
    """Creates a user together with a profile of the given type."""
    user = User.objects.create_user(
        username=username, email=f'{username}@mail.de'
    )
    return UserProfile.objects.create(user=user, type=profile_type)
