from django.urls import path

from rest_framework_simplejwt.views import TokenRefreshView

from .views import LoginView, RegisterView, get_classes

urlpatterns = [
    path('auth/login/', LoginView.as_view(), name="login"),
    path('auth/token/refresh', TokenRefreshView.as_view(), name="token_refresh"),
    path('auth/signup/', RegisterView.as_view(), name="sign_up"),
    path('user/<int:user_id>/classes/', get_classes, name='get_classes'),
]
