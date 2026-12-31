"""Permissions of the reviews app."""

# 2. Third-party
from rest_framework.permissions import BasePermission


class IsReviewer(BasePermission):
    """Only the creator of the review."""

    def has_object_permission(self, request, view, obj):
        """Checks the user against this object."""
        return obj.reviewer_id == request.user.id
