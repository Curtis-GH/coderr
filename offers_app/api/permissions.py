"""Permissions of the offers app."""

# 2. Third-party
from rest_framework.permissions import BasePermission

# 3. Local
from profile_app.models import UserProfile


class IsBusinessUser(BasePermission):
    """Only users with a business profile."""

    def has_permission(self, request, view):
        profile = getattr(request.user, 'profile', None)
        return bool(profile) and profile.type == UserProfile.Type.BUSINESS


class IsOfferOwner(BasePermission):
    """Only the creator of the offer."""

    def has_object_permission(self, request, view, obj):
        return obj.user_id == request.user.id
