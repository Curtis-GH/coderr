"""Views of orders."""

# 2. Third-party
from django.db.models import Q
from rest_framework.generics import ListCreateAPIView, UpdateAPIView
from rest_framework.permissions import IsAuthenticated

# 3. Local
from orders_app.models import Order

from .permissions import IsCustomerUser, IsOrderBusiness
from .serializers import (
    OrderCreateSerializer,
    OrderSerializer,
    OrderStatusSerializer,
)


class OrderListView(ListCreateAPIView):
    """GET and POST /api/orders/"""

    def get_queryset(self):
        """Only orders the user takes part in."""
        user = self.request.user
        return Order.objects.filter(
            Q(customer_user=user) | Q(business_user=user)
        )

    def get_serializer_class(self):
        """Creating takes a package id, reading returns the order."""
        if self.request.method == 'POST':
            return OrderCreateSerializer
        return OrderSerializer

    def get_permissions(self):
        """Only customers can order."""
        classes = [IsAuthenticated]
        if self.request.method == 'POST':
            classes.append(IsCustomerUser)
        return [permission() for permission in classes]

    def perform_create(self, serializer):
        """The logged in user is the customer."""
        serializer.save(customer_user=self.request.user)


class OrderStatusView(UpdateAPIView):
    """PATCH /api/orders/{id}/"""

    queryset = Order.objects.all()
    serializer_class = OrderStatusSerializer
    permission_classes = [IsAuthenticated, IsOrderBusiness]
    http_method_names = ['patch', 'options']
