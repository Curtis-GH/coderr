"""Routes of the offers app."""

# 2. Third-party
from django.urls import path
from rest_framework.routers import SimpleRouter

# 3. Local
from .views import OfferDetailView, OfferViewSet

router = SimpleRouter()
router.register('offers', OfferViewSet, basename='offer')

urlpatterns = [
    path(
        'offerdetails/<int:pk>/',
        OfferDetailView.as_view(),
        name='offerdetail-detail',
    ),
] + router.urls
