from django.contrib import admin

from lms.models import (
    Direction,
    Lesson,
    LessonAttachment,
    Group,
    GroupStudent,
    Attendance,
    LessonLog,
    Homework,
    HomeworkSubmission,
    HomeworkReview,
)


class LessonAttachmentInline(admin.TabularInline):
    model = LessonAttachment
    extra = 0


@admin.register(Direction)
class DirectionAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "age_range", "order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)
    ordering = ("order",)


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("direction", "number", "title_ru", "is_project")
    list_filter = ("direction", "is_project")
    search_fields = ("title_ru", "title_ky")
    ordering = ("direction", "number")
    inlines = [LessonAttachmentInline]
    fieldsets = (
        (None, {"fields": ("direction", "number", "is_project")}),
        ("Название", {"fields": ("title_ru", "title_ky")}),
        ("Сценарий для преподавателя", {"fields": ("teacher_scenario_ru", "teacher_scenario_ky")}),
        ("Материал для студента", {"fields": ("student_content_ru", "student_content_ky")}),
    )


@admin.register(LessonAttachment)
class LessonAttachmentAdmin(admin.ModelAdmin):
    list_display = ("title", "lesson", "file_type", "uploaded_at")
    list_filter = ("file_type",)
    search_fields = ("title",)


class GroupStudentInline(admin.TabularInline):
    model = GroupStudent
    extra = 0
    autocomplete_fields = ("student",)


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ("name", "direction", "teacher", "status", "current_lesson", "started_at")
    list_filter = ("status", "direction")
    search_fields = ("name",)
    autocomplete_fields = ("teacher", "current_lesson")
    inlines = [GroupStudentInline]


@admin.register(GroupStudent)
class GroupStudentAdmin(admin.ModelAdmin):
    list_display = ("group", "student", "enrolled_at")
    autocomplete_fields = ("group", "student")
    search_fields = ("student__phone", "student__last_name")


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("date", "group", "student", "lesson", "status")
    list_filter = ("status", "date", "group")
    search_fields = ("student__last_name", "student__phone")
    autocomplete_fields = ("group", "student", "lesson")
    date_hierarchy = "date"


@admin.register(LessonLog)
class LessonLogAdmin(admin.ModelAdmin):
    list_display = ("group", "lesson", "conducted_at")
    list_filter = ("group",)
    autocomplete_fields = ("group", "lesson")
    date_hierarchy = "conducted_at"


@admin.register(Homework)
class HomeworkAdmin(admin.ModelAdmin):
    list_display = ("lesson", "deadline_days")
    search_fields = ("lesson__title_ru",)
    autocomplete_fields = ("lesson",)


@admin.register(HomeworkSubmission)
class HomeworkSubmissionAdmin(admin.ModelAdmin):
    list_display = ("student", "homework", "status", "submitted_at", "updated_at")
    list_filter = ("status",)
    search_fields = ("student__last_name", "student__phone")
    autocomplete_fields = ("student", "homework")


@admin.register(HomeworkReview)
class HomeworkReviewAdmin(admin.ModelAdmin):
    list_display = ("submission", "grade", "reviewed_by", "reviewed_at")
    list_filter = ("grade",)
    autocomplete_fields = ("submission", "reviewed_by")