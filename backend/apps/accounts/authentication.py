from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed, InvalidToken
from rest_framework_simplejwt.settings import api_settings

from .selectors import get_user_by_id


class SEJWTAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        try:
            user_id = validated_token[api_settings.USER_ID_CLAIM]
        except KeyError:
            raise InvalidToken("Token contains recognizable user identity")

        user = get_user_by_id(user_id=user_id)

        if not user:
            raise AuthenticationFailed("User not found")
        return user
        