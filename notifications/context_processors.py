"""Context processors для всех шаблонов."""

from notifications.models import Notification


def unread_notifications(request):
    """Добавляет в контекст шаблонов количество непрочитанных уведомлений."""
    if not request.user.is_authenticated:
        return {'unread_notifications_count': 0}

    count = Notification.objects.filter(
        recipient=request.user,
        status__in=[Notification.Status.PENDING, Notification.Status.SENT],
    ).count()

    return {'unread_notifications_count': count}