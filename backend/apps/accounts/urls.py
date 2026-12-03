from django.urls import path

from rest_framework_simplejwt.views import TokenRefreshView

from .views import LoginView, RegisterView, get_username

urlpatterns = [
    path('login/', LoginView.as_view(), name="login"),
    path('token/refresh', TokenRefreshView.as_view(), name="token_refresh"),
    path('signup/', RegisterView.as_view(), name="sign_up"),
    path('user/<int:user_id>/', get_username.as_view(), name='get_username'),
]
