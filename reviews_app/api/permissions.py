"""Permissions of the reviews app."""

# 2. Third-party
from rest_framework.permissions import BasePermission

# 3. Local
from profile_app.models import UserProfile


class IsCustomerUser(BasePermission):
    """Only users with a customer profile."""

    def has_permission(self, request, view):
        profile = getattr(request.user, 'profile', None)
        return bool(profile) and profile.type == UserProfile.Type.CUSTOMER
