from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("notifications/", include("notifications.urls")),
    path("dashboard/", include("analytics.urls")),

    # Смена языка интерфейса (встроенный Django view)
    path("i18n/", include("django.conf.urls.i18n")),

    # Наши приложения
    path("", include("users.urls")),
    path("crm/", include("crm.urls")),
    path("lms/", include("lms.urls")),
]

# Отдача медиа-файлов в режиме разработки
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)