"""Views of orders."""

# 2. Third-party
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework.generics import ListCreateAPIView, UpdateAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

# 3. Local
from orders_app.models import Order
from profile_app.api.permissions import IsCustomerUser
from profile_app.models import UserProfile

from .permissions import IsOrderBusiness
from .serializers import (
    OrderCreateSerializer,
    OrderSerializer,
    OrderStatusSerializer,
)


class OrderListView(ListCreateAPIView):
    """GET and POST /api/orders/"""

    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Only orders the user takes part in."""
        user = self.request.user
        return super().get_queryset().filter(
            Q(customer_user=user) | Q(business_user=user)
        )

    def get_serializer_class(self):
        """Creating takes a package id, reading returns the order."""
        if self.request.method == 'POST':
            return OrderCreateSerializer
        return super().get_serializer_class()

    def get_permissions(self):
        """Only customers can order."""
        permissions = super().get_permissions()
        if self.request.method == 'POST':
            permissions.append(IsCustomerUser())
        return permissions

    def perform_create(self, serializer):
        """The logged in user is the customer."""
        serializer.save(customer_user=self.request.user)


class OrderStatusView(UpdateAPIView):
    """PATCH /api/orders/{id}/"""

    queryset = Order.objects.all()
    serializer_class = OrderStatusSerializer
    permission_classes = [IsAuthenticated, IsOrderBusiness]
    http_method_names = ['patch', 'options']


class OrderCountView(APIView):
    """GET /api/order-count/{business_user_id}/"""

    permission_classes = [IsAuthenticated]
    counted_status = Order.Status.IN_PROGRESS
    response_key = 'order_count'

    def get(self, request, business_user_id):
        """Counts the orders of a business user with one status."""
        get_object_or_404(
            UserProfile,
            user_id=business_user_id,
            type=UserProfile.Type.BUSINESS,
        )
        orders = Order.objects.filter(
            business_user_id=business_user_id, status=self.counted_status
        )
        return Response({self.response_key: orders.count()})


class CompletedOrderCountView(OrderCountView):
    """GET /api/completed-order-count/{business_user_id}/"""

    counted_status = Order.Status.COMPLETED
    response_key = 'completed_order_count'
