from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required(login_url="users:login")
def home(request):
    """Главная страница — дашборд в зависимости от роли пользователя."""
    context = {
        "user": request.user,
    }
    return render(request, "users/home.html", context)