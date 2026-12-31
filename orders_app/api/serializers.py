"""Serializers of the orders app."""

# 2. Third-party
from django.shortcuts import get_object_or_404
from rest_framework import serializers

# 3. Local
from offers_app.models import OfferDetail
from orders_app.models import Order

COPIED_FIELDS = [
    'title', 'revisions', 'delivery_time_in_days', 'price', 'features',
    'offer_type',
]


class OrderSerializer(serializers.ModelSerializer):
    """Representation of an order."""

    class Meta:
        model = Order
        fields = [
            'id', 'customer_user', 'business_user', 'title', 'revisions',
            'delivery_time_in_days', 'price', 'features', 'offer_type',
            'status', 'created_at', 'updated_at',
        ]
        read_only_fields = fields


class OrderCreateSerializer(serializers.Serializer):
    """Creates an order from the id of an offer package."""

    offer_detail_id = serializers.IntegerField(min_value=1)

    def create(self, validated_data):
        """Copies the package into a new order; 404 for an unknown id."""
        detail = get_object_or_404(
            OfferDetail.objects.select_related('offer'),
            pk=validated_data['offer_detail_id'],
        )
        copied = {name: getattr(detail, name) for name in COPIED_FIELDS}
        return Order.objects.create(
            customer_user=validated_data['customer_user'],
            business_user_id=detail.offer.user_id,
            **copied,
        )

    def to_representation(self, instance):
        """Answers with all fields of the object."""
        return OrderSerializer(instance).data


class OrderStatusSerializer(serializers.ModelSerializer):
    """Changes the status; no other field may be sent."""

    class Meta:
        model = Order
        fields = ['status']

    def validate(self, attrs):
        """Rejects unknown fields and empty updates."""
        unknown = set(self.initial_data) - set(self.fields)
        if unknown:
            raise serializers.ValidationError(
                {name: 'This field cannot be changed.' for name in unknown}
            )
        if 'status' not in attrs:
            raise serializers.ValidationError(
                {'status': 'This field is required.'}
            )
        return attrs

    def to_representation(self, instance):
        """Answers with all fields of the object."""
        return OrderSerializer(instance).data
