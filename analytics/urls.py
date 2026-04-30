from django.urls import path

from analytics import views

app_name = 'analytics'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('export/excel/', views.dashboard_export_excel, name='dashboard_export_excel'),
]