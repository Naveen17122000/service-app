from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import RegisterView, MyTokenObtainPairView, ProfileView, DeveloperListView, ClientListView

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path("auth/login/", MyTokenObtainPairView.as_view(), name="auth-login"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="auth-token-refresh"),
    path("auth/profile/", ProfileView.as_view(), name="auth-profile"),
    path("users/developers/", DeveloperListView.as_view(), name="users-developers"),
    path("users/clients/", ClientListView.as_view(), name="users-clients"),
]
