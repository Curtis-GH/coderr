"""Routes of the orders app."""

# 2. Third-party
from django.urls import path

# 3. Local
from .views import OrderListView

urlpatterns = [
    path('orders/', OrderListView.as_view(), name='order-list'),
]
