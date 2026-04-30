from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from notifications.models import Notification


@login_required
def notifications_list(request):
    """Список всех уведомлений текущего пользователя."""
    notifications = (
        Notification.objects
        .filter(recipient=request.user)
        .order_by('-created_at')
    )
    context = {
        'notifications': notifications,
    }
    return render(request, 'notifications/notifications_list.html', context)


@login_required
@require_POST
def notification_mark_read(request, pk):
    """Пометить одно уведомление как прочитанное."""
    notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
    notification.status = Notification.Status.READ
    notification.save()

    # Если уведомление имеет ссылку — переходим туда; иначе — обратно на список
    if notification.link:
        return redirect(notification.link)
    return redirect('notifications:notifications_list')


@login_required
@require_POST
def notifications_mark_all_read(request):
    """Пометить все уведомления текущего пользователя как прочитанные."""
    Notification.objects.filter(
        recipient=request.user,
        status__in=[Notification.Status.PENDING, Notification.Status.SENT],
    ).update(status=Notification.Status.READ)
    return redirect('notifications:notifications_list')