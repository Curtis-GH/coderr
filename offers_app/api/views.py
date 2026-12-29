"""Views of offers and their packages."""

# 2. Third-party
from django.db.models import Min
from rest_framework.generics import RetrieveAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.viewsets import ModelViewSet

# 3. Local
from offers_app.models import Offer, OfferDetail

from .filters import filter_offers
from .pagination import OfferPagination
from .permissions import IsBusinessUser, IsOfferOwner
from .serializers import (
    OfferDetailSerializer,
    OfferListSerializer,
    OfferRetrieveSerializer,
    OfferWriteSerializer,
)


class OfferViewSet(ModelViewSet):
    """CRUD of /api/offers/."""

    queryset = Offer.objects.select_related('user').prefetch_related(
        'details'
    ).annotate(
        min_price=Min('details__price'),
        min_delivery_time=Min('details__delivery_time_in_days'),
    )
    serializer_class = OfferWriteSerializer
    pagination_class = OfferPagination
    permission_classes = [IsAuthenticated]
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']
    lookup_value_regex = r'\d+'

    def get_queryset(self):
        """The list can be filtered, searched and ordered."""
        queryset = super().get_queryset()
        if self.action == 'list':
            return filter_offers(queryset, self.request.query_params)
        return queryset

    def get_serializer_class(self):
        """Reading and writing use different representations."""
        readers = {
            'list': OfferListSerializer,
            'retrieve': OfferRetrieveSerializer,
        }
        return readers.get(self.action, self.serializer_class)

    def get_permissions(self):
        """The list is public, writing is restricted."""
        classes = {
            'list': [AllowAny],
            'create': [IsAuthenticated, IsBusinessUser],
            'partial_update': [IsAuthenticated, IsOfferOwner],
            'destroy': [IsAuthenticated, IsOfferOwner],
        }.get(self.action, self.permission_classes)
        return [permission() for permission in classes]

    def perform_create(self, serializer):
        """The logged in user is the creator."""
        serializer.save(user=self.request.user)


class OfferDetailView(RetrieveAPIView):
    """GET /api/offerdetails/{id}/"""

    queryset = OfferDetail.objects.all()
    serializer_class = OfferDetailSerializer
    permission_classes = [IsAuthenticated]
