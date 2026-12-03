from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .selectors import get_classes_for_user
from .serializers import InputSerializer
from .services import login_user, register_user


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = InputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tokens = login_user(**serializer.validated_data)
        return Response(tokens, status=status.HTTP_200_OK)


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = InputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        register_user(**serializer.validated_data)
        return Response(status=status.HTTP_201_CREATED)


def get_classes(request, user_id):
    user = get_object_or_404(User, id=user_id)
    classes = get_classes_for_user(id=user.id)
    class_list = [{'id': course.id, 'title': course.title} for course in classes]
    return JsonResponse({'classes': class_list})



class GetClassesView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, user_id):
        user = get_object_or_404(User, id=user_id)
        classes = get_classes_for_user(id=user.id)
        class_list = [{'id': course.id, 'title': course.title} for course in classes]
        return Response({'classes': class_list})