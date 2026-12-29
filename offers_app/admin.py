"""Admin configuration of the offers app."""

# 2. Third-party
from django.contrib import admin

# 3. Local
from .models import Offer, OfferDetail


class OfferDetailInline(admin.TabularInline):
    """Packages shown inside their offer."""

    model = OfferDetail
    extra = 0


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    """List view of the offers."""

    list_display = ['id', 'title', 'user', 'updated_at']
    search_fields = ['title', 'user__username']
    inlines = [OfferDetailInline]
