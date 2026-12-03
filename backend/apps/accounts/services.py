from typing import Dict
from rest_framework.exceptions import ValidationError
from rest_framework_simplejwt.exceptions import AuthenticationFailed
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Student, Teacher, User
from .selectors import get_user_by_unique_id


def register_user(*, unique_id: str, password: str) -> User:
    student = Student.objects.filter(unique_id=unique_id).first()
    if student:
        role = "Student"
        full_name = student.full_name
    else:
        teacher = Teacher.objects.filter(unique_id=unique_id).first()
        if not teacher:
            raise ValidationError({"unique_id": "No student or teacher profile has this ID."})
        role = "Teacher"
        full_name = teacher.full_name

    if User.objects.filter(unique_id=unique_id).exists():
        raise ValidationError({"unique_id": "This ID is already registered."})

    return User.objects.create_user(
        unique_id=unique_id,
        password=password,
        full_name=full_name,
        role=role,
    )


def get_tokens_for_user(*, user: User) -> dict[str, str]:
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access":str(refresh.access_token),
        "role": str(user.role),
        "id": str(user.id),
        "unique_id": user.unique_id,
        "full_name": user.full_name,
    }

def login_user(*, unique_id: str, password: str) -> Dict[str, str]:
    user = get_user_by_unique_id(unique_id=unique_id)

    if not user or not user.check_password(password):
        raise AuthenticationFailed("Invalid credentials")

    return get_tokens_for_user(user=user)
