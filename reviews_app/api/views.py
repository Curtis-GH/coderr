"""Views of reviews."""

# 2. Third-party
from rest_framework.generics import (
    DestroyAPIView,
    ListCreateAPIView,
    UpdateAPIView,
)
from rest_framework.permissions import IsAuthenticated

# 3. Local
from profile_app.api.permissions import IsCustomerUser
from reviews_app.models import Review

from .filters import filter_reviews
from .permissions import IsReviewer
from .serializers import ReviewSerializer, ReviewUpdateSerializer


class ReviewListView(ListCreateAPIView):
    """GET and POST /api/reviews/"""

    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """The list can be filtered and ordered."""
        return filter_reviews(
            super().get_queryset(), self.request.query_params
        )

    def get_permissions(self):
        """Only customers can write reviews."""
        permissions = super().get_permissions()
        if self.request.method == 'POST':
            permissions.append(IsCustomerUser())
        return permissions

    def perform_create(self, serializer):
        """The logged in user is the reviewer."""
        serializer.save(reviewer=self.request.user)


class ReviewDetailView(UpdateAPIView, DestroyAPIView):
    """PATCH and DELETE /api/reviews/{id}/"""

    queryset = Review.objects.all()
    serializer_class = ReviewUpdateSerializer
    permission_classes = [IsAuthenticated, IsReviewer]
    http_method_names = ['patch', 'delete', 'options']
