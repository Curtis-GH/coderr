"""Views for registration and login."""

# 2. Third-party
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

# 3. Local
from .serializers import LoginSerializer, RegistrationSerializer


def build_auth_response(user, status_code):
    """Returns token and user data as required by the documentation."""
    token, _ = Token.objects.get_or_create(user=user)
    data = {
        'token': token.key,
        'username': user.username,
        'email': user.email,
        'user_id': user.id,
    }
    return Response(data, status=status_code)


class PublicAuthView(GenericAPIView):
    """Base of the open endpoints.

    Authentication is switched off, so that an outdated token sent by the
    client cannot block registration or login with a 401.
    """

    authentication_classes = []
    permission_classes = [AllowAny]


class RegistrationView(PublicAuthView):
    """POST /api/registration/"""

    serializer_class = RegistrationSerializer

    def post(self, request):
        """Creates a new customer or business user."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return build_auth_response(serializer.save(), status.HTTP_201_CREATED)


class LoginView(PublicAuthView):
    """POST /api/login/"""

    serializer_class = LoginSerializer

    def post(self, request):
        """Returns the token of an existing user."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        return build_auth_response(user, status.HTTP_200_OK)
