"""
users/serializers.py

Handles:
  - User registration (input validation rejects malformed/duplicate data
    before it reaches the database - defence in depth)
  - Profile read/update
  - Custom JWT claims so the React frontend can read `role`, `name`,
    `email` directly from the decoded access token without an extra call.
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Lightweight, safe-to-expose representation of a user."""

    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id", "username", "first_name", "last_name", "full_name",
            "email", "role", "phone", "company_name", "date_joined",
        ]
        read_only_fields = ["id", "role", "date_joined"]

    def get_full_name(self, obj):
        return obj.get_full_name() or obj.username


class RegisterSerializer(serializers.ModelSerializer):
    """
    Public registration endpoint.

    Only `client` and `developer` roles can self-register. Admin accounts
    are provisioned separately (createsuperuser / Django admin) so a
    malicious user cannot register themselves as an admin.
    """
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            "id", "username", "first_name", "last_name", "email",
            "password", "password_confirm", "role", "phone", "company_name",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs.pop("password_confirm"):
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})

        role = attrs.get("role", User.Role.CLIENT)
        if role not in (User.Role.CLIENT, User.Role.DEVELOPER):
            raise serializers.ValidationError({"role": "Self-registration is only allowed for client or developer roles."})

        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)  # hashed by Django using the configured bcrypt hasher
        user.save()
        return user


class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Adds custom claims (role, name, email) to the JWT payload."""

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.role
        token["name"] = user.get_full_name() or user.username
        token["email"] = user.email
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user).data
        return data
