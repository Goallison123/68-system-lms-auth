from typing import cast

from django.shortcuts import get_object_or_404
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Class, Teacher, User
from .selectors import get_classes_for_user
from .serializers import InputSerializer
from .services import login_user, register_user


class CreateClassSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=15)
    starts_at = serializers.DateTimeField()
    ends_at = serializers.DateTimeField()

    def validate(self, attrs):
        if attrs["starts_at"] >= attrs["ends_at"]:
            raise serializers.ValidationError(
                {"ends_at": "The end date and time must be after the start date and time."}
            )
        return attrs


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = cast(
            InputSerializer,
            InputSerializer(data=request.data, many=False),
        )
        serializer.is_valid(raise_exception=True)
        credentials = serializer.get_validated_input()
        tokens = login_user(
            unique_id=credentials["unique_id"],
            password=credentials["password"],
        )
        return Response(tokens, status=status.HTTP_200_OK)


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = cast(
            InputSerializer,
            InputSerializer(data=request.data, many=False),
        )
        serializer.is_valid(raise_exception=True)
        credentials = serializer.get_validated_input()
        user = register_user(
            unique_id=credentials["unique_id"],
            password=credentials["password"],
        )
        return Response(
            {"id": str(user.id), "unique_id": user.unique_id},
            status=status.HTTP_201_CREATED,
        )



class GetClassesView(APIView):
    def get(self, request, user_id):
        user = get_object_or_404(User, id=user_id)
        if request.user.pk != user.pk:
            return Response(status=status.HTTP_403_FORBIDDEN)
        classes = get_classes_for_user(user_id=user.id)
        class_list = [{'id': course.id, 'title': course.title} for course in classes]
        return Response({'classes': class_list})

    def post(self, request, user_id):
        user = get_object_or_404(User, id=user_id)
        if request.user.pk != user.pk:
            return Response(status=status.HTTP_403_FORBIDDEN)
        if user.role != "Teacher":
            return Response(
                {"detail": "Only teachers can create classes."},
                status=status.HTTP_403_FORBIDDEN,
            )

        teacher = Teacher.objects.filter(unique_id=user.unique_id).first()
        if teacher is None:
            return Response(
                {"detail": "Your teacher profile or its school could not be found."},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = CreateClassSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        classroom = Class.objects.create(
            school_id=teacher.school_id,
            **serializer.validated_data,
        )
        teacher.assigned_classes.add(classroom)
        return Response(
            {"id": classroom.id, "title": classroom.title},
            status=status.HTTP_201_CREATED,
        )