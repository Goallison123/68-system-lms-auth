from typing import Optional
from .models import User, Class


def get_user_by_unique_id(*, unique_id: str) -> Optional[User]:
    return User.objects.filter(unique_id=unique_id, is_active=True).first()

def get_user_by_id(*, user_id: str) -> Optional[User]:
    return User.objects.filter(id=user_id, is_active=True).first()

def get_classes_for_user(*, id: str) -> list:
    user = get_user_by_id(user_id=id)
    if user and user.role == "Student":
        return list(Class.objects.filter(student__id=user.id))
    elif user and user.role == "Teacher":
        return list(Class.objects.filter(teacher__id=user.id))
    elif user and user.role == "Admin":
        return list(Class.objects.all())
    else:
        return []