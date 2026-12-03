from typing import Optional
from .models import User


def get_user_by_unique_id(*, unique_id: str) -> Optional[User]:
    return User.objects.filter(unique_id=unique_id, is_active=True).first()

def get_user_by_id(*, user_id: str) -> Optional[User]:
    return User.objects.filter(id=user_id, is_active=True).first()