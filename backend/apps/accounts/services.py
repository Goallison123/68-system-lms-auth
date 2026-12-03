from typing import Dict
from rest_framework_simplejwt.exceptions import AuthenticationFailed
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User
from .selectors import get_user_by_unique_id

def register_user(*, name: str, password: str, **extra_fields) -> User:
    return User.objects.create_user(full_name=name, password=password, **extra_fields)


def get_tokens_for_user(*, user: User) -> dict[str, str]:
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access":str(refresh.access_token),
        "role": str(user.role),
        "id": str(user.id),
        "full_name": user.full_name,
    }

def login_user(*, unique_id: str, password: str) -> Dict[str, str]:
    user = get_user_by_unique_id(unique_id=unique_id)

    if not user or not user.check_password(password):
        raise AuthenticationFailed("Invalid credintials")

    return get_tokens_for_user(user=user)
