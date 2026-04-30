from django.urls import path

from notifications import views

app_name = 'notifications'

urlpatterns = [
    path('', views.notifications_list, name='notifications_list'),
    path('<int:pk>/read/', views.notification_mark_read, name='notification_mark_read'),
    path('mark-all-read/', views.notifications_mark_all_read, name='notifications_mark_all_read'),
]