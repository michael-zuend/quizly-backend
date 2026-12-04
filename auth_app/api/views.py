"""Views for register, login, logout and token refresh."""

from django.conf import settings
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from auth_app.utils import (
    blacklist_refresh_token,
    create_access_token,
    delete_login_cookies,
    get_user_data,
    set_access_cookie,
    set_login_cookies,
)

from .mixins import PublicAuthViewMixin
from .serializers import LoginSerializer, RegistrationSerializer

# Logout message as defined in the API documentation.
LOGOUT_MESSAGE = (
    "Log-Out successfully! All Tokens will be deleted. "
    "Refresh token is now invalid."
)


class RegistrationView(PublicAuthViewMixin, APIView):
    """Register a new user."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "register"

    def post(self, request):
        """Validate the data and create the user."""
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"detail": "User created successfully!"},
            status=status.HTTP_201_CREATED,
        )


class LoginView(PublicAuthViewMixin, APIView):
    """Log in a user and set the JWT cookies."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request):
        """Check the credentials and send the tokens as cookies."""
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        response = Response({
            "detail": "Login successfully!", "user": get_user_data(user),
        })
        set_login_cookies(response, RefreshToken.for_user(user))
        return response


class LogoutView(APIView):
    """Log out the user, blacklist the refresh token, delete the cookies."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Invalidate the refresh token and remove both cookies."""
        raw_token = request.COOKIES.get(settings.AUTH_COOKIE_REFRESH)
        blacklist_refresh_token(raw_token)
        response = Response({"detail": LOGOUT_MESSAGE})
        delete_login_cookies(response)
        return response


class TokenRefreshView(PublicAuthViewMixin, APIView):
    """Create a new access token from the refresh token cookie."""

    permission_classes = [AllowAny]

    def post(self, request):
        """Validate the refresh cookie and set a new access cookie."""
        raw_token = request.COOKIES.get(settings.AUTH_COOKIE_REFRESH)
        access_token = create_access_token(raw_token)
        response = Response({"detail": "Token refreshed"})
        set_access_cookie(response, access_token)
        return response
