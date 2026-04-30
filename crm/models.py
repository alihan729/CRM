from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from lms.models import Direction, Group


class Lead(models.Model):
    """Потенциальный клиент (лид)."""

    class Source(models.TextChoices):
        RECOMMENDATION = "recommendation", _("Рекомендация")
        TELEGRAM = "telegram", _("Telegram")
        INSTAGRAM = "instagram", _("Instagram")
        PASSING_BY = "passing_by", _("Проходил мимо")
        OTHER = "other", _("Другое")

    class Status(models.TextChoices):
        NEW = "new", _("Новый")
        CONTACTED = "contacted", _("Связались")
        TRIAL = "trial", _("Пробный урок")
        PAID = "paid", _("Оплатил")
        STUDYING = "studying", _("Учится")
        REFUSED = "refused", _("Отказ")

    name = models.CharField(_("ФИО"), max_length=200)
    phone = models.CharField(_("Телефон"), max_length=20)
    child_age = models.PositiveIntegerField(_("Возраст ребёнка"), null=True, blank=True)
    source = models.CharField(_("Источник"), max_length=20, choices=Source.choices, default=Source.OTHER)
    status = models.CharField(_("Статус"), max_length=20, choices=Status.choices, default=Status.NEW)
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_leads",
        limit_choices_to={"role": "admin"},
        verbose_name=_("Ответственный"),
    )
    notes = models.TextField(_("Заметки"), blank=True)
    created_at = models.DateTimeField(_("Создан"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Обновлён"), auto_now=True)

    class Meta:
        verbose_name = _("Лид")
        verbose_name_plural = _("Лиды")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.get_status_display()})"


class LeadInteraction(models.Model):
    """История взаимодействий с лидом."""

    class Type(models.TextChoices):
        CALL = "call", _("Звонок")
        MESSAGE = "message", _("Сообщение")
        MEETING = "meeting", _("Встреча")

    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="interactions", verbose_name=_("Лид"))
    type = models.CharField(_("Тип"), max_length=20, choices=Type.choices)
    comment = models.TextField(_("Комментарий"))
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="lead_interactions",
        verbose_name=_("Кто добавил"),
    )
    created_at = models.DateTimeField(_("Дата"), auto_now_add=True)

    class Meta:
        verbose_name = _("Взаимодействие с лидом")
        verbose_name_plural = _("Взаимодействия с лидами")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.lead} - {self.get_type_display()}"


class Student(models.Model):
    """Профиль студента: расширение User для учебных данных."""

    class Status(models.TextChoices):
        ACTIVE = "active", _("Активный")
        FROZEN = "frozen", _("Заморожен")
        COMPLETED = "completed", _("Завершил")
        EXPELLED = "expelled", _("Отчислен")

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="student_profile",
        limit_choices_to={"role": "student"},
        verbose_name=_("Пользователь"),
    )
    group = models.ForeignKey(
        Group,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="students",
        verbose_name=_("Группа"),
    )
    direction = models.ForeignKey(
        Direction,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="students",
        verbose_name=_("Направление"),
    )
    enrollment_date = models.DateField(_("Дата зачисления"), null=True, blank=True)
    status = models.CharField(_("Статус"), max_length=20, choices=Status.choices, default=Status.ACTIVE)
    teacher_notes = models.TextField(_("Заметки преподавателя"), blank=True)
    created_at = models.DateTimeField(_("Создан"), auto_now_add=True)

    class Meta:
        verbose_name = _("Студент")
        verbose_name_plural = _("Студенты")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} ({self.get_status_display()})"


class Tariff(models.Model):
    """Тарифы: помесячная, пакет, разовая."""

    class Kind(models.TextChoices):
        MONTHLY = "monthly", _("Помесячно")
        PACKAGE = "package", _("Пакет (4 мес)")
        ONE_TIME = "one_time", _("Разовая")

    name = models.CharField(_("Название"), max_length=100)
    kind = models.CharField(_("Тип"), max_length=20, choices=Kind.choices)
    direction = models.ForeignKey(
        Direction,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tariffs",
        verbose_name=_("Направление"),
    )
    price = models.DecimalField(_("Цена (сом)"), max_digits=10, decimal_places=2)
    months_covered = models.PositiveIntegerField(_("Покрывает месяцев"), default=1)
    is_active = models.BooleanField(_("Активен"), default=True)
    created_at = models.DateTimeField(_("Создан"), auto_now_add=True)

    class Meta:
        verbose_name = _("Тариф")
        verbose_name_plural = _("Тарифы")
        ordering = ["-is_active", "name"]

    def __str__(self):
        return f"{self.name} - {self.price} сом"


class Payment(models.Model):
    """Оплата студента."""

    class PaymentType(models.TextChoices):
        CASH = "cash", _("Наличные")
        TRANSFER = "transfer", _("Перевод")

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="payments", verbose_name=_("Студент"))
    tariff = models.ForeignKey(
        Tariff,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="payments",
        verbose_name=_("Тариф"),
    )
    amount = models.DecimalField(_("Сумма (сом)"), max_digits=10, decimal_places=2)
    payment_type = models.CharField(_("Тип оплаты"), max_length=20, choices=PaymentType.choices, default=PaymentType.CASH)
    payment_date = models.DateField(_("Дата оплаты"))
    period_start = models.DateField(_("Период с"))
    period_end = models.DateField(_("Период по"))
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="recorded_payments",
        verbose_name=_("Принял оплату"),
    )
    comment = models.TextField(_("Комментарий"), blank=True)
    created_at = models.DateTimeField(_("Создан"), auto_now_add=True)

    class Meta:
        verbose_name = _("Оплата")
        verbose_name_plural = _("Оплаты")
        ordering = ["-payment_date"]

    def __str__(self):
        return f"{self.student} - {self.amount} сом ({self.payment_date})"


class Expense(models.Model):
    """Расходы учебного центра."""

    class Category(models.TextChoices):
        RENT = "rent", _("Аренда")
        SALARY = "salary", _("Зарплата")
        SUPPLIES = "supplies", _("Расходные материалы")
        UTILITIES = "utilities", _("Коммунальные")
        MARKETING = "marketing", _("Маркетинг")
        OTHER = "other", _("Другое")

    category = models.CharField(_("Категория"), max_length=20, choices=Category.choices)
    amount = models.DecimalField(_("Сумма (сом)"), max_digits=10, decimal_places=2)
    description = models.TextField(_("Описание"), blank=True)
    date = models.DateField(_("Дата"))
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="recorded_expenses",
        verbose_name=_("Кто записал"),
    )
    created_at = models.DateTimeField(_("Создан"), auto_now_add=True)

    class Meta:
        verbose_name = _("Расход")
        verbose_name_plural = _("Расходы")
        ordering = ["-date"]

    def __str__(self):
        return f"{self.get_category_display()} - {self.amount} сом ({self.date})"