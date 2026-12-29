"""Routes of the orders app."""

# 2. Third-party
from django.urls import path

# 3. Local
from .views import (
    CompletedOrderCountView,
    OrderCountView,
    OrderListView,
    OrderStatusView,
)

urlpatterns = [
    path('orders/', OrderListView.as_view(), name='order-list'),
    path(
        'orders/<int:pk>/', OrderStatusView.as_view(), name='order-detail'
    ),
    path(
        'order-count/<int:business_user_id>/',
        OrderCountView.as_view(),
        name='order-count',
    ),
    path(
        'completed-order-count/<int:business_user_id>/',
        CompletedOrderCountView.as_view(),
        name='completed-order-count',
    ),
]
