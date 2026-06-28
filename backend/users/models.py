"""
users/models.py

Table 1 of 6: User
Root table of the schema. Every other table references this table via
foreign keys (client, assigned_to, uploaded_by, user, actor ...).

Roles are constrained with an ENUM-style choices field so an invalid
role (e.g. a typo like "amdin") is rejected at the database layer -
defence in depth alongside serializer validation.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "admin", "Admin"
        DEVELOPER = "developer", "Developer"
        CLIENT = "client", "Client"

    email = models.EmailField(unique=True)
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.CLIENT,
        db_index=True,  # frequently filtered on (e.g. "all developers")
    )
    phone = models.CharField(max_length=20, blank=True, null=True)
    company_name = models.CharField(max_length=150, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.role})"

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN

    @property
    def is_developer(self):
        return self.role == self.Role.DEVELOPER

    @property
    def is_client(self):
        return self.role == self.Role.CLIENT
