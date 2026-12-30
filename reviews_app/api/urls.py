"""Routes of the reviews app."""

# 2. Third-party
from django.urls import path

# 3. Local
from .views import ReviewListView

urlpatterns = [
    path('reviews/', ReviewListView.as_view(), name='review-list'),
]
