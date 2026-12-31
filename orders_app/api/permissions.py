"""Permissions of the orders app."""

# 2. Third-party
from rest_framework.permissions import BasePermission


class IsOrderBusiness(BasePermission):
    """Only the business user who received the order."""

    def has_object_permission(self, request, view, obj):
        """Checks the user against this object."""
        return obj.business_user_id == request.user.id
