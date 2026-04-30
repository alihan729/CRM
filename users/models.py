from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from users.managers import UserManager

class User(AbstractUser):
    """Пользователь системы. Логин — по номеру телефона."""

    class Role(models.TextChoices):
        ADMIN = "admin", _("Администратор")
        TEACHER = "teacher", _("Преподаватель")
        STUDENT = "student", _("Студент")
        PARENT = "parent", _("Родитель")

    class Language(models.TextChoices):
        KY = "ky", _("Кыргызча")
        RU = "ru", _("Русский")

    # Убираем стандартное поле username, логин будет по phone
    username = None
    email = models.EmailField(_("Email"), blank=True, null=True)

    phone = models.CharField(
        _("Телефон"),
        max_length=20,
        unique=True,
        help_text=_("Формат: +996XXXXXXXXX"),
    )
    role = models.CharField(
        _("Роль"),
        max_length=20,
        choices=Role.choices,
        default=Role.STUDENT,
    )
    language_preference = models.CharField(
        _("Язык интерфейса"),
        max_length=2,
        choices=Language.choices,
        default=Language.RU,
    )
    first_name = models.CharField(_("Имя"), max_length=100)
    last_name = models.CharField(_("Фамилия"), max_length=100)
    is_active = models.BooleanField(_("Активен"), default=True)
    created_at = models.DateTimeField(_("Дата создания"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Дата обновления"), auto_now=True)

    # Указываем, что логин — по полю phone
    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    objects = UserManager()
    class Meta:

        verbose_name = _("Пользователь")
        verbose_name_plural = _("Пользователи")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.last_name} {self.first_name} ({self.get_role_display()})"



class ParentStudent(models.Model):
    """Связь родитель ↔ студент (многие-ко-многим)."""

    parent = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="children_links",
        limit_choices_to={"role": User.Role.PARENT},
        verbose_name=_("Родитель"),
    )
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="parent_links",
        limit_choices_to={"role": User.Role.STUDENT},
        verbose_name=_("Студент"),
    )
    created_at = models.DateTimeField(_("Дата привязки"), auto_now_add=True)

    class Meta:
        verbose_name = _("Связь родитель-студент")
        verbose_name_plural = _("Связи родитель-студент")
        unique_together = ("parent", "student")

    def __str__(self):
        return f"{self.parent} → {self.student}"