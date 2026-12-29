"""Serializers of offers and their packages."""

# 2. Third-party
from django.contrib.auth.models import User
from django.db import transaction
from django.urls import reverse
from rest_framework import serializers

# 3. Local
from offers_app.models import Offer, OfferDetail


class OfferDetailSerializer(serializers.ModelSerializer):
    """Complete data of one package."""

    features = serializers.ListField(child=serializers.CharField())

    class Meta:
        model = OfferDetail
        fields = [
            'id', 'title', 'revisions', 'delivery_time_in_days', 'price',
            'features', 'offer_type',
        ]


class DetailLinkSerializer(serializers.ModelSerializer):
    """Short relative link to a package, used in the offer list."""

    url = serializers.SerializerMethodField()

    class Meta:
        model = OfferDetail
        fields = ['id', 'url']

    def get_url(self, obj):
        """Returns the path as shown in the documentation."""
        return f'/offerdetails/{obj.pk}/'


class AbsoluteDetailLinkSerializer(DetailLinkSerializer):
    """Full link to a package, used for a single offer."""

    def get_url(self, obj):
        """Returns the absolute URL of the package."""
        path = reverse('offerdetail-detail', args=[obj.pk])
        return self.context['request'].build_absolute_uri(path)


class UserDetailsSerializer(serializers.ModelSerializer):
    """Name of the offer creator."""

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username']


class OfferListSerializer(serializers.ModelSerializer):
    """Entry of the offer list."""

    details = DetailLinkSerializer(many=True, read_only=True)
    min_price = serializers.ReadOnlyField()
    min_delivery_time = serializers.ReadOnlyField()
    user_details = UserDetailsSerializer(source='user', read_only=True)

    class Meta:
        model = Offer
        fields = [
            'id', 'user', 'title', 'image', 'description', 'created_at',
            'updated_at', 'details', 'min_price', 'min_delivery_time',
            'user_details',
        ]


class OfferRetrieveSerializer(serializers.ModelSerializer):
    """A single offer."""

    details = AbsoluteDetailLinkSerializer(many=True, read_only=True)
    min_price = serializers.ReadOnlyField()
    min_delivery_time = serializers.ReadOnlyField()

    class Meta:
        model = Offer
        fields = [
            'id', 'user', 'title', 'image', 'description', 'created_at',
            'updated_at', 'details', 'min_price', 'min_delivery_time',
        ]


class OfferWriteSerializer(serializers.ModelSerializer):
    """Creates and updates an offer together with its packages."""

    details = OfferDetailSerializer(many=True)

    class Meta:
        model = Offer
        fields = ['id', 'title', 'image', 'description', 'details']

    def validate_details(self, value):
        """A new offer needs all types, an update names each type once."""
        types = [detail.get('offer_type') for detail in value]
        if None in types or len(types) != len(set(types)):
            raise serializers.ValidationError(
                'Every detail needs its own offer_type.'
            )
        if not self.instance and set(types) != set(OfferDetail.Type.values):
            raise serializers.ValidationError(
                'An offer needs a basic, standard and premium detail.'
            )
        return value

    @transaction.atomic
    def create(self, validated_data):
        """Saves the offer and its three packages."""
        details = validated_data.pop('details')
        offer = Offer.objects.create(**validated_data)
        for detail in details:
            OfferDetail.objects.create(offer=offer, **detail)
        return offer

    @transaction.atomic
    def update(self, instance, validated_data):
        """Changes only the given fields; package ids stay the same."""
        existing = {item.offer_type: item for item in instance.details.all()}
        for data in validated_data.pop('details', []):
            self.update_detail(existing.get(data['offer_type']), data)
        return super().update(instance, validated_data)

    def update_detail(self, detail, data):
        """Writes the given values into one package."""
        if detail is None:
            raise serializers.ValidationError(
                {'details': 'This offer has no detail of this type.'}
            )
        for field, value in data.items():
            setattr(detail, field, value)
        detail.save()
