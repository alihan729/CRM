"""Сервис для создания уведомлений внутри системы."""

from notifications.models import Notification


def notify(recipient, notification_type, title, message, link=''):
    """
    Создаёт уведомление для пользователя.

    :param recipient: User, кому отправляем
    :param notification_type: значение из Notification.Type (например 'new_lead')
    :param title: заголовок уведомления
    :param message: текст уведомления
    :param link: куда вести при клике (например '/crm/leads/5/')
    :return: созданный Notification
    """
    if recipient is None:
        return None

    return Notification.objects.create(
        recipient=recipient,
        type=notification_type,
        title=title,
        message=message,
        link=link,
        status=Notification.Status.SENT,
    )


def notify_admins(notification_type, title, message, link=''):
    """
    Отправляет уведомление всем администраторам системы.
    """
    from django.contrib.auth import get_user_model
    User = get_user_model()

    admins = User.objects.filter(role='admin', is_active=True)
    created = []
    for admin in admins:
        n = notify(admin, notification_type, title, message, link)
        if n:
            created.append(n)
    return created