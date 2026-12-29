"""Permissions of the orders app."""

# 2. Third-party
from rest_framework.permissions import BasePermission

# 3. Local
from profile_app.models import UserProfile


class IsCustomerUser(BasePermission):
    """Only users with a customer profile."""

    def has_permission(self, request, view):
        profile = getattr(request.user, 'profile', None)
        return bool(profile) and profile.type == UserProfile.Type.CUSTOMER


class IsOrderBusiness(BasePermission):
    """Only the business user who received the order."""

    def has_object_permission(self, request, view, obj):
        return obj.business_user_id == request.user.id
