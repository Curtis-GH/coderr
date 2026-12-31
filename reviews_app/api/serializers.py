"""Serializers of the reviews app."""

# 2. Third-party
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied

# 3. Local
from profile_app.models import UserProfile
from reviews_app.models import Review


class ReviewSerializer(serializers.ModelSerializer):
    """Reads and creates reviews."""

    class Meta:
        model = Review
        fields = [
            'id', 'business_user', 'reviewer', 'rating', 'description',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['reviewer']
        # A second review is answered with 403 in create(), not with 400.
        validators = []

    def validate_business_user(self, value):
        """Only business users can be rated."""
        profile = getattr(value, 'profile', None)
        if not profile or profile.type != UserProfile.Type.BUSINESS:
            raise serializers.ValidationError('This is not a business user.')
        return value

    def create(self, validated_data):
        """One review per reviewer and business user."""
        review, created = Review.objects.get_or_create(
            reviewer=validated_data.pop('reviewer'),
            business_user=validated_data.pop('business_user'),
            defaults=validated_data,
        )
        if not created:
            raise PermissionDenied('You have already reviewed this user.')
        return review


class ReviewUpdateSerializer(serializers.ModelSerializer):
    """Changes rating and description; no other field may be sent."""

    class Meta:
        model = Review
        fields = ['rating', 'description']

    def validate(self, attrs):
        """Rejects unknown fields and empty updates."""
        unknown = set(self.initial_data) - set(self.fields)
        if unknown:
            raise serializers.ValidationError(
                {name: 'This field cannot be changed.' for name in unknown}
            )
        if not attrs:
            raise serializers.ValidationError('No data to update.')
        return attrs

    def to_representation(self, instance):
        """Answers with all fields of the object."""
        return ReviewSerializer(instance).data
