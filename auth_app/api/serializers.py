"""Serializers for registration and login."""

# 2. Third-party
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db import transaction
from rest_framework import serializers

# 3. Local
from profile_app.models import UserProfile


class RegistrationSerializer(serializers.ModelSerializer):
    """Validates the registration data and creates user and profile."""

    repeated_password = serializers.CharField(write_only=True)
    type = serializers.ChoiceField(
        choices=UserProfile.Type.choices, write_only=True
    )

    class Meta:
        model = User
        fields = [
            'username', 'email', 'password', 'repeated_password', 'type'
        ]
        extra_kwargs = {
            'password': {'write_only': True},
            'email': {'required': True, 'allow_blank': False},
        }

    def validate_email(self, value):
        """Rejects an email address that is already in use."""
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('This email is already in use.')
        return value

    def validate(self, attrs):
        """Checks that both passwords are equal."""
        if attrs['password'] != attrs.pop('repeated_password'):
            raise serializers.ValidationError(
                {'repeated_password': 'The passwords do not match.'}
            )
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        """Creates the user with a hashed password and its profile."""
        profile_type = validated_data.pop('type')
        user = User.objects.create_user(**validated_data)
        UserProfile.objects.create(user=user, type=profile_type)
        return user


class LoginSerializer(serializers.Serializer):
    """Checks username and password."""

    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        """Adds the authenticated user to the validated data."""
        user = authenticate(**attrs)
        if user is None:
            raise serializers.ValidationError(
                {'detail': 'Invalid username or password.'}
            )
        attrs['user'] = user
        return attrs
