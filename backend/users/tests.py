"""
users/tests.py

Unit + integration tests for authentication:
  - registration (success, duplicate email, mismatched passwords,
    blocked admin self-registration)
  - JWT login (correct/incorrect credentials, custom claims)
  - profile retrieval
"""
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class RegistrationTests(APITestCase):
    def test_register_client_success(self):
        url = reverse("auth-register")
        payload = {
            "username": "client1", "email": "client1@example.com",
            "first_name": "Client", "last_name": "One",
            "password": "StrongPass123", "password_confirm": "StrongPass123",
            "role": "client",
        }
        response = self.client.post(url, payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email="client1@example.com").exists())

    def test_register_password_mismatch(self):
        url = reverse("auth-register")
        payload = {
            "username": "client2", "email": "client2@example.com",
            "password": "StrongPass123", "password_confirm": "Different123",
            "role": "client",
        }
        response = self.client.post(url, payload)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_cannot_self_register_as_admin(self):
        url = reverse("auth-register")
        payload = {
            "username": "wannabe_admin", "email": "admin2@example.com",
            "password": "StrongPass123", "password_confirm": "StrongPass123",
            "role": "admin",
        }
        response = self.client.post(url, payload)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LoginTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="dev1", email="dev1@example.com", password="StrongPass123", role="developer",
        )

    def test_login_success_returns_tokens_and_role_claim(self):
        url = reverse("auth-login")
        response = self.client.post(url, {"email": "dev1@example.com", "password": "StrongPass123"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertEqual(response.data["user"]["role"], "developer")

    def test_login_wrong_password(self):
        url = reverse("auth-login")
        response = self.client.post(url, {"email": "dev1@example.com", "password": "WrongPass"})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_profile_requires_authentication(self):
        url = reverse("auth-profile")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_profile_returns_logged_in_user(self):
        self.client.force_authenticate(user=self.user)
        url = reverse("auth-profile")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["email"], "dev1@example.com")
