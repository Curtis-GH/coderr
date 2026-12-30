"""Views of reviews."""

# 2. Third-party
from rest_framework.generics import ListCreateAPIView
from rest_framework.permissions import IsAuthenticated

# 3. Local
from reviews_app.models import Review

from .filters import filter_reviews
from .permissions import IsCustomerUser
from .serializers import ReviewSerializer


class ReviewListView(ListCreateAPIView):
    """GET and POST /api/reviews/"""

    queryset = Review.objects.all()
    serializer_class = ReviewSerializer

    def get_queryset(self):
        """The list can be filtered and ordered."""
        return filter_reviews(
            super().get_queryset(), self.request.query_params
        )

    def get_permissions(self):
        """Only customers can write reviews."""
        classes = [IsAuthenticated]
        if self.request.method == 'POST':
            classes.append(IsCustomerUser)
        return [permission() for permission in classes]

    def perform_create(self, serializer):
        """The logged in user is the reviewer."""
        serializer.save(reviewer=self.request.user)
