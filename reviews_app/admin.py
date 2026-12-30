"""Admin configuration of the reviews app."""

# 2. Third-party
from django.contrib import admin

# 3. Local
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """List view of the reviews."""

    list_display = [
        'id', 'business_user', 'reviewer', 'rating', 'updated_at',
    ]
    list_filter = ['rating']
    search_fields = ['business_user__username', 'reviewer__username']
