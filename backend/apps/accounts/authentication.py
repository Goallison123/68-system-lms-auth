from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed, InvalidToken
from rest_framework_simplejwt.settings import api_settings

from .selectors import get_user_by_unique_id


class SEJWTAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        user_id_claim = api_settings.USER_ID_CLAIM
        if not isinstance(user_id_claim, str):
            raise InvalidToken("Token contains an invalid user identity claim")

        try:
            user_id = validated_token[user_id_claim]
        except KeyError:
            raise InvalidToken("Token contains no recognizable user identity")

        if not isinstance(user_id, str):
            raise InvalidToken("Token contains an invalid user identity")

        user = get_user_by_unique_id(unique_id=user_id)

        if not user:
            raise AuthenticationFailed("User not found")
        return user
        