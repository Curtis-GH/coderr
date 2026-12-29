"""Views of the user profiles."""

# 2. Third-party
from rest_framework.generics import ListAPIView, RetrieveUpdateAPIView
from rest_framework.permissions import IsAuthenticated

# 3. Local
from profile_app.models import UserProfile

from .permissions import IsOwnerOrReadOnly
from .serializers import (
    BusinessProfileSerializer,
    CustomerProfileSerializer,
    ProfileSerializer,
)


class ProfileDetailView(RetrieveUpdateAPIView):
    """GET and PATCH /api/profile/{pk}/, pk is the id of the user."""

    queryset = UserProfile.objects.select_related('user')
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]
    lookup_field = 'user_id'
    lookup_url_kwarg = 'pk'
    http_method_names = ['get', 'patch', 'head', 'options']


class BusinessProfileListView(ListAPIView):
    """GET /api/profiles/business/"""

    queryset = UserProfile.objects.select_related('user').filter(
        type=UserProfile.Type.BUSINESS
    )
    serializer_class = BusinessProfileSerializer
    permission_classes = [IsAuthenticated]


class CustomerProfileListView(ListAPIView):
    """GET /api/profiles/customer/"""

    queryset = UserProfile.objects.select_related('user').filter(
        type=UserProfile.Type.CUSTOMER
    )
    serializer_class = CustomerProfileSerializer
    permission_classes = [IsAuthenticated]
