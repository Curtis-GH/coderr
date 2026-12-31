"""Database models of the reviews app."""

# 2. Third-party
from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Review(models.Model):
    """A customer's rating of a business user."""

    business_user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='received_reviews'
    )
    reviewer = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='written_reviews'
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'review'
        verbose_name_plural = 'reviews'
        ordering = ['-updated_at', '-id']
        constraints = [
            models.UniqueConstraint(
                fields=['business_user', 'reviewer'],
                name='one_review_per_business_user',
            )
        ]

    def __str__(self):
        """Readable name, for example in the admin panel."""
        return f'{self.reviewer} -> {self.business_user}: {self.rating}'
