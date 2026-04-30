from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class Direction(models.Model):
    """Направление обучения: Scratch / HTML-CSS / Python."""

    class Slug(models.TextChoices):
        SCRATCH = "scratch", "Scratch"
        HTML_CSS = "html_css", "HTML/CSS"
        PYTHON = "python", "Python"

    name = models.CharField(_("Название"), max_length=100)
    slug = models.CharField(_("Код"), max_length=20, choices=Slug.choices, unique=True)
    age_range = models.CharField(_("Возраст"), max_length=20, help_text=_("Например: 10-13"))
    description = models.TextField(_("Описание"), blank=True)
    order = models.PositiveIntegerField(_("Порядок"), default=0)
    is_active = models.BooleanField(_("Активно"), default=True)
    created_at = models.DateTimeField(_("Создано"), auto_now_add=True)

    class Meta:
        verbose_name = _("Направление")
        verbose_name_plural = _("Направления")
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class Lesson(models.Model):
    """Урок внутри направления. Всего 32 урока на направление."""

    direction = models.ForeignKey(
        Direction,
        on_delete=models.CASCADE,
        related_name="lessons",
        verbose_name=_("Направление"),
    )
    number = models.PositiveIntegerField(_("Номер урока"), help_text=_("От 1 до 32"))
    title_ru = models.CharField(_("Название (ру)"), max_length=200)
    title_ky = models.CharField(_("Название (ky)"), max_length=200, blank=True)

    teacher_scenario_ru = models.TextField(_("Сценарий для преподавателя (ру)"), blank=True)
    teacher_scenario_ky = models.TextField(_("Сценарий для преподавателя (ky)"), blank=True)
    student_content_ru = models.TextField(_("Материал для студента (ру)"), blank=True)
    student_content_ky = models.TextField(_("Материал для студента (ky)"), blank=True)

    is_project = models.BooleanField(_("Проектный урок (milestone)"), default=False)
    created_at = models.DateTimeField(_("Создано"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Обновлено"), auto_now=True)

    class Meta:
        verbose_name = _("Урок")
        verbose_name_plural = _("Уроки")
        unique_together = ("direction", "number")
        ordering = ["direction", "number"]

    def __str__(self):
        return f"{self.direction.name} — Урок {self.number}: {self.title_ru}"


class LessonAttachment(models.Model):
    """Файлы, прикреплённые к уроку: картинки, PDF, архивы с кодом."""

    class FileType(models.TextChoices):
        IMAGE = "image", _("Изображение")
        PDF = "pdf", _("PDF")
        ARCHIVE = "archive", _("Архив")
        CODE = "code", _("Код")
        OTHER = "other", _("Другое")

    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="attachments", verbose_name=_("Урок"))
    title = models.CharField(_("Название"), max_length=200)
    file = models.FileField(_("Файл"), upload_to="lessons/%Y/%m/")
    file_type = models.CharField(_("Тип файла"), max_length=20, choices=FileType.choices, default=FileType.OTHER)
    uploaded_at = models.DateTimeField(_("Загружено"), auto_now_add=True)

    class Meta:
        verbose_name = _("Файл урока")
        verbose_name_plural = _("Файлы уроков")
        ordering = ["lesson", "uploaded_at"]

    def __str__(self):
        return f"{self.title} ({self.lesson})"


class Group(models.Model):
    """Учебная группа: направление + преподаватель + студенты + расписание."""

    class Status(models.TextChoices):
        ACTIVE = "active", _("Активна")
        COMPLETED = "completed", _("Завершена")
        ARCHIVED = "archived", _("В архиве")

    name = models.CharField(_("Название"), max_length=100)
    direction = models.ForeignKey(Direction, on_delete=models.PROTECT, related_name="groups", verbose_name=_("Направление"))
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="teaching_groups",
        limit_choices_to={"role": "teacher"},
        verbose_name=_("Преподаватель"),
    )
    max_students = models.PositiveIntegerField(_("Макс. студентов"), default=15)
    schedule_json = models.JSONField(_("Расписание"), default=dict, blank=True)
    current_lesson = models.ForeignKey(
        Lesson,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="current_for_groups",
        verbose_name=_("Текущий урок"),
    )
    status = models.CharField(_("Статус"), max_length=20, choices=Status.choices, default=Status.ACTIVE)
    started_at = models.DateField(_("Дата старта"), null=True, blank=True)
    created_at = models.DateTimeField(_("Создано"), auto_now_add=True)

    class Meta:
        verbose_name = _("Группа")
        verbose_name_plural = _("Группы")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.direction.name})"


class GroupStudent(models.Model):
    """Студент в группе."""

    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name="students_links", verbose_name=_("Группа"))
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="group_links",
        limit_choices_to={"role": "student"},
        verbose_name=_("Студент"),
    )
    enrolled_at = models.DateTimeField(_("Добавлен"), auto_now_add=True)

    class Meta:
        verbose_name = _("Студент в группе")
        verbose_name_plural = _("Студенты в группах")
        unique_together = ("group", "student")

    def __str__(self):
        return f"{self.student} в {self.group}"


class Attendance(models.Model):
    """Посещаемость: отметка по каждому студенту на каждом уроке."""

    class Status(models.TextChoices):
        PRESENT = "present", _("Присутствовал")
        ABSENT = "absent", _("Отсутствовал")
        LATE = "late", _("Опоздал")

    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name="attendances", verbose_name=_("Группа"))
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="attendances",
        limit_choices_to={"role": "student"},
        verbose_name=_("Студент"),
    )
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="attendances", verbose_name=_("Урок"))
    date = models.DateField(_("Дата"))
    status = models.CharField(_("Статус"), max_length=20, choices=Status.choices, default=Status.PRESENT)
    marked_at = models.DateTimeField(_("Отмечено"), auto_now_add=True)

    class Meta:
        verbose_name = _("Посещаемость")
        verbose_name_plural = _("Посещаемость")
        unique_together = ("group", "student", "lesson", "date")
        ordering = ["-date"]

    def __str__(self):
        return f"{self.student} - {self.lesson} ({self.get_status_display()})"


class LessonLog(models.Model):
    """Журнал проведённых уроков: комментарий преподавателя после урока."""

    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name="lesson_logs", verbose_name=_("Группа"))
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="logs", verbose_name=_("Урок"))
    conducted_at = models.DateTimeField(_("Проведён"))
    teacher_comment = models.TextField(_("Комментарий преподавателя"), blank=True)
    created_at = models.DateTimeField(_("Создано"), auto_now_add=True)

    class Meta:
        verbose_name = _("Журнал урока")
        verbose_name_plural = _("Журнал уроков")
        ordering = ["-conducted_at"]

    def __str__(self):
        return f"{self.group} - урок {self.lesson.number}"

class Homework(models.Model):
    """Домашнее задание, привязанное к уроку."""

    lesson = models.OneToOneField(
        Lesson,
        on_delete=models.CASCADE,
        related_name="homework",
        verbose_name=_("Урок"),
    )
    description_ru = models.TextField(_("Описание задания (ру)"))
    description_ky = models.TextField(_("Описание задания (ky)"), blank=True)
    deadline_days = models.PositiveIntegerField(
        _("Срок (дней)"),
        default=7,
        help_text=_("Дедлайн в днях от выдачи ДЗ"),
    )
    created_at = models.DateTimeField(_("Создано"), auto_now_add=True)

    class Meta:
        verbose_name = _("Домашнее задание")
        verbose_name_plural = _("Домашние задания")

    def __str__(self):
        return f"ДЗ к уроку: {self.lesson}"


class HomeworkSubmission(models.Model):
    """Сдача ДЗ студентом."""

    class Status(models.TextChoices):
        NOT_ASSIGNED = "not_assigned", _("Не задано")
        ASSIGNED = "assigned", _("Задано")
        ON_REVIEW = "on_review", _("На проверке")
        ACCEPTED = "accepted", _("Принято")
        REWORK = "rework", _("Доработать")

    homework = models.ForeignKey(
        Homework,
        on_delete=models.CASCADE,
        related_name="submissions",
        verbose_name=_("Домашнее задание"),
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="homework_submissions",
        limit_choices_to={"role": "student"},
        verbose_name=_("Студент"),
    )
    content = models.TextField(_("Текст ответа"), blank=True)
    file = models.FileField(_("Файл"), upload_to="homework/%Y/%m/", blank=True, null=True)
    link = models.URLField(_("Ссылка"), blank=True)
    status = models.CharField(
        _("Статус"),
        max_length=20,
        choices=Status.choices,
        default=Status.ASSIGNED,
    )
    submitted_at = models.DateTimeField(_("Сдано"), null=True, blank=True)
    created_at = models.DateTimeField(_("Создано"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Обновлено"), auto_now=True)

    class Meta:
        verbose_name = _("Сдача ДЗ")
        verbose_name_plural = _("Сдачи ДЗ")
        unique_together = ("homework", "student")
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.student} - {self.homework} ({self.get_status_display()})"


class HomeworkReview(models.Model):
    """Проверка ДЗ преподавателем."""

    class Grade(models.TextChoices):
        NOT_SUBMITTED = "not_submitted", _("Не сдано")
        PARTIAL = "partial", _("Частично")
        DONE = "done", _("Сдано")
        EXCELLENT = "excellent", _("Отлично")

    submission = models.OneToOneField(
        HomeworkSubmission,
        on_delete=models.CASCADE,
        related_name="review",
        verbose_name=_("Сдача ДЗ"),
    )
    grade = models.CharField(
        _("Оценка"),
        max_length=20,
        choices=Grade.choices,
    )
    comment = models.TextField(_("Комментарий"), blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="homework_reviews",
        limit_choices_to={"role": "teacher"},
        verbose_name=_("Проверил"),
    )
    reviewed_at = models.DateTimeField(_("Проверено"), auto_now_add=True)

    class Meta:
        verbose_name = _("Проверка ДЗ")
        verbose_name_plural = _("Проверки ДЗ")
        ordering = ["-reviewed_at"]

    def __str__(self):
        return f"{self.submission} - {self.get_grade_display()}"