"""Shared test data of the review tests."""

# 3. Local
from reviews_app.models import Review


def create_review(reviewer, business, rating=4):
    """Stores a review."""
    return Review.objects.create(
        reviewer=reviewer, business_user=business, rating=rating,
        description='Good',
    )
