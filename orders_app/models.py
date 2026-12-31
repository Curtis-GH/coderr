"""Database models of the orders app."""

# 2. Third-party
from django.contrib.auth.models import User
from django.db import models


class Order(models.Model):
    """A package a customer has bought.

    The package data is copied, so later changes or the deletion of an offer
    do not alter existing orders.
    """

    class Status(models.TextChoices):
        """The possible states of an order."""

        IN_PROGRESS = 'in_progress', 'In progress'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    customer_user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='customer_orders'
    )
    business_user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='business_orders'
    )
    title = models.CharField(max_length=200)
    revisions = models.IntegerField(help_text='-1 means unlimited.')
    delivery_time_in_days = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    features = models.JSONField(default=list, blank=True)
    offer_type = models.CharField(max_length=10)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.IN_PROGRESS
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'order'
        verbose_name_plural = 'orders'
        ordering = ['-created_at', '-id']

    def __str__(self):
        """Readable name, for example in the admin panel."""
        return f'{self.title} ({self.status})'
