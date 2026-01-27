from django.urls import path
from rest_framework_simplejwt.views import TokenVerifyView

from .views import (
    RegisterView,
    CustomTokenObtainPairView,
    CustomTokenRefreshView,
    MeView,
    UserListView,
    UserDetailView,
)


urlpatterns = [
    path("users/", UserListView.as_view(), name="user-list"),
    path("users/<int:pk>/", UserDetailView.as_view(), name="user-detail"),
    path("users/register/", RegisterView.as_view(), name="auth-register"),
    path("users/login/", CustomTokenObtainPairView.as_view(), name="auth-login"),
    path("users/refresh/", CustomTokenRefreshView.as_view(), name="auth-refresh"),
    path("users/verify/", TokenVerifyView.as_view(), name="auth-verify"),
    path("users/profile/", MeView.as_view(), name="auth-me"),
]

