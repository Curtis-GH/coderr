"""Routes of the reviews app."""

# 2. Third-party
from django.urls import path

# 3. Local
from .views import ReviewDetailView, ReviewListView

urlpatterns = [
    path('reviews/', ReviewListView.as_view(), name='review-list'),
    path(
        'reviews/<int:pk>/',
        ReviewDetailView.as_view(),
        name='review-detail',
    ),
]
