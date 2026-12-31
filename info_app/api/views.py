"""Views of platform-wide information."""

# 2. Third-party
from django.db.models import Avg
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

# 3. Local
from offers_app.models import Offer
from profile_app.models import UserProfile
from reviews_app.models import Review


class BaseInfoView(APIView):
    """GET /api/base-info/"""

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        """Counts reviews, business users and offers of the platform."""
        average = Review.objects.aggregate(value=Avg('rating'))['value']
        businesses = UserProfile.objects.filter(
            type=UserProfile.Type.BUSINESS
        )
        return Response({
            'review_count': Review.objects.count(),
            'average_rating': round(average or 0, 1),
            'business_profile_count': businesses.count(),
            'offer_count': Offer.objects.count(),
        })
