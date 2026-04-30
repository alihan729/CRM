from django.contrib import admin

from crm.models import Lead, LeadInteraction, Student, Tariff, Payment, Expense


class LeadInteractionInline(admin.TabularInline):
    model = LeadInteraction
    extra = 0
    readonly_fields = ("created_at", "created_by")


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "child_age", "source", "status", "assigned_to", "created_at")
    list_filter = ("status", "source", "created_at")
    search_fields = ("name", "phone")
    autocomplete_fields = ("assigned_to",)
    inlines = [LeadInteractionInline]
    date_hierarchy = "created_at"


@admin.register(LeadInteraction)
class LeadInteractionAdmin(admin.ModelAdmin):
    list_display = ("lead", "type", "created_by", "created_at")
    list_filter = ("type",)
    autocomplete_fields = ("lead", "created_by")


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("user", "group", "direction", "status", "enrollment_date")
    list_filter = ("status", "direction", "group")
    search_fields = ("user__phone", "user__first_name", "user__last_name")
    autocomplete_fields = ("user", "group", "direction")


@admin.register(Tariff)
class TariffAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "direction", "price", "months_covered", "is_active")
    list_filter = ("kind", "is_active", "direction")
    search_fields = ("name",)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("student", "amount", "payment_type", "payment_date", "period_start", "period_end")
    list_filter = ("payment_type", "payment_date")
    search_fields = ("student__user__phone", "student__user__last_name")
    autocomplete_fields = ("student", "tariff", "recorded_by")
    date_hierarchy = "payment_date"


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ("category", "amount", "date", "description", "recorded_by")
    list_filter = ("category", "date")
    search_fields = ("description",)
    autocomplete_fields = ("recorded_by",)
    date_hierarchy = "date"