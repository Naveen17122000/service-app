from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("id", "username", "email", "first_name", "last_name", "role", "is_active")
    list_filter = ("role", "is_active", "is_staff")
    fieldsets = UserAdmin.fieldsets + (
        ("Portal Profile", {"fields": ("role", "phone", "company_name")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Portal Profile", {"fields": ("role", "phone", "company_name", "email")}),
    )
