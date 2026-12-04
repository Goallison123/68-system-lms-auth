from django.urls import path

from rest_framework_simplejwt.views import TokenRefreshView

from .views import GetClassesView, LoginView, RegisterView

urlpatterns = [
    path('auth/login/', LoginView.as_view(), name="login"),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name="token_refresh"),
    path('auth/signup/', RegisterView.as_view(), name="sign_up"),
    path('user/<str:user_id>/classes/', GetClassesView.as_view(), name='get_classes'),
]
