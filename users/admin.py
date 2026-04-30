from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from users.models import User, ParentStudent


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Админка пользователей."""

    list_display = ("phone", "last_name", "first_name", "role", "is_active", "created_at")
    list_filter = ("role", "is_active", "language_preference")
    search_fields = ("phone", "first_name", "last_name")
    ordering = ("-created_at",)

    fieldsets = (
        (None, {"fields": ("phone", "password")}),
        ("Личная информация", {"fields": ("first_name", "last_name", "email")}),
        ("Роль и язык", {"fields": ("role", "language_preference")}),
        ("Права", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Даты", {"fields": ("last_login", "date_joined")}),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("phone", "first_name", "last_name", "role", "password1", "password2"),
        }),
    )


@admin.register(ParentStudent)
class ParentStudentAdmin(admin.ModelAdmin):
    """Админка связей родитель-студент."""

    list_display = ("parent", "student", "created_at")
    search_fields = ("parent__phone", "student__phone", "parent__last_name", "student__last_name")
    autocomplete_fields = ("parent", "student")