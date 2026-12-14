from typing import cast

from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Class, Teacher, User, Questions
from .selectors import get_classes_for_user, get_questions
from .serializers import AuthCredentialsSerializer, CreateClassSerializer
from .services import login_user, register_user


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = cast(
            AuthCredentialsSerializer,
            AuthCredentialsSerializer(data=request.data, many=False),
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
            AuthCredentialsSerializer,
            AuthCredentialsSerializer(data=request.data, many=False),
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

class GetQuestionsAndOwner(APIView):
        def get(self, request, class_id):
            question_class = get_object_or_404(Questions, class_id=class_id)
            if question_class.class_id != Questions.class_id:
                return Response({
                    "detail": "No class found for this request"
                }, status=status.HTTP_204_NO_CONTENT)
            questions = get_questions(class_id=class_id)

            return Response(
                {
                    "question": questions
                }
            )

        def post(self, request, class_id):
            question_class = get_object_or_404(Questions, class_id=class_id)
            if question_class.class_id != Questions.class_id:
                return Response({
                    "detail": "No class found for this request"
                }, status=status.HTTP_204_NO_CONTENT)
            serializer = CreateClassSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            question = Questions.objects.create(
                class_id=question_class,
                **serializer.validated_data,
            )
            return Response(
                {
                    "id": question.id,
                    "question": question.question,
                    "posted_by": question.user_id
                },
                status=status.HTTP_201_CREATED,
            )