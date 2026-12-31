"""Database models of the offers app."""

# 2. Third-party
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.db import models


class Offer(models.Model):
    """A service a business user offers in three packages."""

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='offers'
    )
    title = models.CharField(max_length=200)
    image = models.ImageField(upload_to='offers/', null=True, blank=True)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'offer'
        verbose_name_plural = 'offers'
        ordering = ['-updated_at', '-id']

    def __str__(self):
        """Readable name, for example in the admin panel."""
        return self.title


class OfferDetail(models.Model):
    """One package (basic, standard or premium) of an offer."""

    class Type(models.TextChoices):
        """The possible types."""

        BASIC = 'basic', 'Basic'
        STANDARD = 'standard', 'Standard'
        PREMIUM = 'premium', 'Premium'

    offer = models.ForeignKey(
        Offer, on_delete=models.CASCADE, related_name='details'
    )
    title = models.CharField(max_length=200)
    revisions = models.IntegerField(
        validators=[MinValueValidator(-1)], help_text='-1 means unlimited.'
    )
    delivery_time_in_days = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )
    price = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    features = models.JSONField(default=list, blank=True)
    offer_type = models.CharField(max_length=10, choices=Type.choices)

    class Meta:
        verbose_name = 'offer detail'
        verbose_name_plural = 'offer details'
        ordering = ['id']
        constraints = [
            models.UniqueConstraint(
                fields=['offer', 'offer_type'], name='unique_type_per_offer'
            )
        ]

    def __str__(self):
        """Readable name, for example in the admin panel."""
        return f'{self.offer.title} - {self.offer_type}'
