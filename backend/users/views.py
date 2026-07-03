"""
users/views.py

API Endpoints (4 of the 16):
  1. POST   /api/v1/auth/register/        - public registration
  2. POST   /api/v1/auth/login/           - JWT login (custom claims)
  3. POST   /api/v1/auth/token/refresh/   - silent token refresh (SimpleJWT default view, wired in urls.py)
  4. GET/PUT /api/v1/auth/profile/        - view / update own profile

Plus an admin-only helper:
  5. GET    /api/v1/users/developers/     - list developers (for the assignment dropdown)
"""
from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from .permissions import IsAdmin
from .serializers import RegisterSerializer, UserSerializer, MyTokenObtainPairSerializer

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """POST /api/v1/auth/register/ - anyone can create a client/developer account."""
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {"success": True, "message": "Account created successfully.", "data": UserSerializer(user).data},
            status=status.HTTP_201_CREATED,
        )


class MyTokenObtainPairView(TokenObtainPairView):
    """POST /api/v1/auth/login/ - returns access + refresh tokens with custom claims."""
    serializer_class = MyTokenObtainPairSerializer


class ProfileView(generics.RetrieveUpdateAPIView):
    """GET/PUT/PATCH /api/v1/auth/profile/ - the logged-in user's own profile."""
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class DeveloperListView(generics.ListAPIView):
    """
    GET /api/v1/users/developers/ - admin only.
    Powers the "assign to developer" dropdown on the admin dashboard.
    """
    serializer_class = UserSerializer
    permission_classes = [IsAdmin]

    def get_queryset(self):
        return User.objects.filter(role=User.Role.DEVELOPER).order_by("first_name", "username")


class ClientListView(generics.ListAPIView):
    """
    GET /api/v1/users/clients/ - admin only.
    Powers the "client" dropdown when creating a new project.
    """
    serializer_class = UserSerializer
    permission_classes = [IsAdmin]

    def get_queryset(self):
        return User.objects.filter(role=User.Role.CLIENT).order_by("first_name", "username")
