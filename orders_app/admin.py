"""Admin configuration of the orders app."""

# 2. Third-party
from django.contrib import admin

# 3. Local
from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """List view of the orders."""

    list_display = [
        'id', 'title', 'customer_user', 'business_user', 'status',
        'created_at',
    ]
    list_filter = ['status']
    search_fields = [
        'title', 'customer_user__username', 'business_user__username'
    ]
