"""Routes of the orders app."""

# 2. Third-party
from django.urls import path

# 3. Local
from .views import OrderListView, OrderStatusView

urlpatterns = [
    path('orders/', OrderListView.as_view(), name='order-list'),
    path(
        'orders/<int:pk>/', OrderStatusView.as_view(), name='order-detail'
    ),
]
