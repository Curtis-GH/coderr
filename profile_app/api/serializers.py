"""Serializers of the user profiles."""

# 2. Third-party
from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

# 3. Local
from profile_app.models import UserProfile


class BaseProfileSerializer(serializers.ModelSerializer):
    """Fields of the profile and its user that every response contains."""

    username = serializers.CharField(source='user.username', read_only=True)
    first_name = serializers.CharField(
        source='user.first_name', allow_blank=True,
        max_length=150, required=False,
    )
    last_name = serializers.CharField(
        source='user.last_name', allow_blank=True,
        max_length=150, required=False,
    )


class ProfileSerializer(BaseProfileSerializer):
    """Single profile, readable and partially editable."""

    email = serializers.EmailField(source='user.email', required=False)

    class Meta:
        model = UserProfile
        fields = [
            'user', 'username', 'first_name', 'last_name', 'file',
            'location', 'tel', 'description', 'working_hours', 'type',
            'email', 'created_at',
        ]
        read_only_fields = ['user', 'type', 'created_at']

    def validate_email(self, value):
        """Rejects an email address of another user."""
        others = User.objects.exclude(pk=self.instance.user_id)
        if others.filter(email__iexact=value).exists():
            raise serializers.ValidationError('This email is already in use.')
        return value

    @transaction.atomic
    def update(self, instance, validated_data):
        """Saves the user fields and the profile fields."""
        for field, value in validated_data.pop('user', {}).items():
            setattr(instance.user, field, value)
        instance.user.save()
        if 'file' in validated_data:
            validated_data['uploaded_at'] = timezone.now()
        return super().update(instance, validated_data)


class BusinessProfileSerializer(BaseProfileSerializer):
    """Entry of the business list."""

    class Meta:
        model = UserProfile
        fields = [
            'user', 'username', 'first_name', 'last_name', 'file',
            'location', 'tel', 'description', 'working_hours', 'type',
        ]


class CustomerProfileSerializer(BaseProfileSerializer):
    """Entry of the customer list."""

    class Meta:
        model = UserProfile
        fields = [
            'user', 'username', 'first_name', 'last_name', 'file',
            'location', 'tel', 'description', 'working_hours',
            'uploaded_at', 'type',
        ]
