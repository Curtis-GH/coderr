"""Database models of the profile app."""

# 2. Third-party
from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    """Additional data of a user. Name and email stay on the User model."""

    class Type(models.TextChoices):
        """The possible types."""

        CUSTOMER = 'customer', 'Customer'
        BUSINESS = 'business', 'Business'

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='profile'
    )
    type = models.CharField(max_length=10, choices=Type.choices)
    file = models.ImageField(upload_to='profiles/', blank=True)
    location = models.CharField(max_length=100, blank=True)
    tel = models.CharField(max_length=30, blank=True)
    description = models.TextField(blank=True)
    working_hours = models.CharField(max_length=50, blank=True)
    uploaded_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'user profile'
        verbose_name_plural = 'user profiles'
        ordering = ['user_id']

    def __str__(self):
        """Readable name, for example in the admin panel."""
        return f'{self.user.username} ({self.type})'
