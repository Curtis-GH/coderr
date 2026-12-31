"""Permissions of the profile app."""

# 2. Third-party
from rest_framework.permissions import SAFE_METHODS, BasePermission

# 3. Local
from profile_app.models import UserProfile


class IsOwnerOrReadOnly(BasePermission):
    """Everybody may read a profile, only its owner may change it."""

    def has_object_permission(self, request, view, obj):
        """Checks the user against this object."""
        return request.method in SAFE_METHODS or obj.user == request.user


class IsCustomerUser(BasePermission):
    """Only users with a customer profile."""

    def has_permission(self, request, view):
        """Checks the profile type of the logged in user."""
        profile = getattr(request.user, 'profile', None)
        return bool(profile) and profile.type == UserProfile.Type.CUSTOMER
