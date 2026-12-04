"""Helper functions for the auth cookies."""

from django.conf import settings
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken


def set_auth_cookie(response, name, value, lifetime):
    """Set one JWT as a secure HttpOnly cookie."""
    response.set_cookie(
        name,
        value,
        max_age=int(lifetime.total_seconds()),
        httponly=True,
        secure=settings.AUTH_COOKIE_SECURE,
        samesite=settings.AUTH_COOKIE_SAMESITE,
    )


def set_access_cookie(response, access_token):
    """Set only the access token cookie (used by the token refresh)."""
    lifetime = settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"]
    set_auth_cookie(
        response, settings.AUTH_COOKIE_ACCESS, str(access_token), lifetime
    )


def set_login_cookies(response, refresh):
    """Set the access and refresh token cookies after login."""
    set_access_cookie(response, refresh.access_token)
    lifetime = settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"]
    set_auth_cookie(
        response, settings.AUTH_COOKIE_REFRESH, str(refresh), lifetime
    )


def delete_login_cookies(response):
    """Remove both JWT cookies from the browser."""
    samesite = settings.AUTH_COOKIE_SAMESITE
    response.delete_cookie(settings.AUTH_COOKIE_ACCESS, samesite=samesite)
    response.delete_cookie(settings.AUTH_COOKIE_REFRESH, samesite=samesite)


def get_user_data(user):
    """Return the public user data for the login response."""
    return {"id": user.id, "username": user.username, "email": user.email}


def blacklist_refresh_token(raw_token):
    """Put a refresh token on the blacklist, ignore invalid tokens."""
    try:
        RefreshToken(raw_token).blacklist()
    except TokenError:
        pass


def create_access_token(raw_token):
    """Validate the refresh token and return a new access token."""
    if raw_token is None:
        # No cookie means not logged in: 401 instead of 400.
        raise InvalidToken("Refresh token cookie is missing.")
    serializer = TokenRefreshSerializer(data={"refresh": raw_token})
    try:
        serializer.is_valid(raise_exception=True)
    except TokenError as error:
        raise InvalidToken(error.args[0])
    return serializer.validated_data["access"]
