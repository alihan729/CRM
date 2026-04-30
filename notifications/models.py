from django.conf import settings
from django.db import models


class Notification(models.Model):
    """Уведомление пользователю внутри системы."""

    class Type(models.TextChoices):
        NEW_LESSON = "new_lesson", "Новый урок"
        HOMEWORK_ASSIGNED = "homework_assigned", "ДЗ задано"
        HOMEWORK_REVIEWED = "homework_reviewed", "ДЗ проверено"
        PAYMENT_SOON = "payment_soon", "Скоро оплата"
        PAYMENT_OVERDUE = "payment_overdue", "Задолженность"
        LESSON_MISSED = "lesson_missed", "Пропущен урок"
        NEW_LEAD = "new_lead", "Новый лид"
        CALL_REMINDER = "call_reminder", "Перезвонить"
        OTHER = "other", "Другое"

    class Status(models.TextChoices):
        PENDING = "pending", "Ожидает"
        SENT = "sent", "Отправлено"
        READ = "read", "Прочитано"
        FAILED = "failed", "Ошибка"

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
        verbose_name="Получатель",
    )
    type = models.CharField("Тип", max_length=30, choices=Type.choices, default=Type.OTHER)
    title = models.CharField("Заголовок", max_length=200)
    message = models.TextField("Сообщение")
    link = models.CharField(
        "Ссылка (внутри системы)",
        max_length=500,
        blank=True,
        help_text="Куда вести при клике, например: /homework/123/",
    )
    status = models.CharField("Статус", max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    sent_at = models.DateTimeField("Отправлено", null=True, blank=True)
    read_at = models.DateTimeField("Прочитано", null=True, blank=True)

    class Meta:
        verbose_name = "Уведомление"
        verbose_name_plural = "Уведомления"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.recipient} - {self.title}"


class NotificationTemplate(models.Model):
    """Шаблон уведомления (текст для разных типов)."""

    type = models.CharField(
        "Тип",
        max_length=30,
        choices=Notification.Type.choices,
        unique=True,
    )
    title_ru = models.CharField("Заголовок (ру)", max_length=200)
    title_ky = models.CharField("Заголовок (ky)", max_length=200, blank=True)
    message_ru = models.TextField("Сообщение (ру)", help_text="Можно использовать переменные: {name}, {amount} и т.д.")
    message_ky = models.TextField("Сообщение (ky)", blank=True)
    is_active = models.BooleanField("Активен", default=True)
    updated_at = models.DateTimeField("Обновлён", auto_now=True)

    class Meta:
        verbose_name = "Шаблон уведомления"
        verbose_name_plural = "Шаблоны уведомлений"

    def __str__(self):
        return f"Шаблон: {self.get_type_display()}"