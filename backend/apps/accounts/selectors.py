from typing import Optional
from .models import Class, Teacher, User


def get_user_by_unique_id(*, unique_id: str) -> Optional[User]:
    return User.objects.filter(unique_id=unique_id, is_active=True).first()

def get_user_by_id(*, user_id: str) -> Optional[User]:
    return User.objects.filter(id=user_id, is_active=True).first()

def get_classes_for_user(*, user_id: str) -> list[Class]:
    user = get_user_by_id(user_id=user_id)
    if user and user.role == "Student":
        return list(Class.objects.filter(student__unique_id=user.unique_id))
    elif user and user.role == "Teacher":
        teacher = Teacher.objects.filter(unique_id=user.unique_id).first()
        if teacher:
            return list(teacher.assigned_classes.all())
    elif user and user.role == "Admin":
        return list(Class.objects.all())
    return []