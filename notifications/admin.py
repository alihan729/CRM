from django.contrib import admin

from notifications.models import Notification, NotificationTemplate


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("recipient", "type", "title", "status", "created_at", "read_at")
    list_filter = ("type", "status", "created_at")
    search_fields = ("title", "message", "recipient__phone", "recipient__last_name")
    autocomplete_fields = ("recipient",)
    date_hierarchy = "created_at"
    readonly_fields = ("created_at", "sent_at", "read_at")


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    list_display = ("type", "title_ru", "is_active", "updated_at")
    list_filter = ("is_active", "type")
    search_fields = ("title_ru", "title_ky")
    fieldsets = (
        (None, {"fields": ("type", "is_active")}),
        ("Русский", {"fields": ("title_ru", "message_ru")}),
        ("Кыргызча", {"fields": ("title_ky", "message_ky")}),
    )