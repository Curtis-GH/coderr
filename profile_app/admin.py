"""Admin configuration of the profile app."""

# 2. Third-party
from django.contrib import admin

# 3. Local
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """List view of the user profiles."""

    list_display = ['id', 'user', 'type', 'location', 'created_at']
    list_filter = ['type']
    search_fields = ['user__username', 'user__email']
