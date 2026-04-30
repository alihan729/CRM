from django.urls import path

from crm import views

app_name = "crm"

urlpatterns = [
    # Лиды
    path("leads/", views.leads_list, name="leads_list"),
    path("leads/new/", views.lead_create, name="lead_create"),
    path("leads/<int:lead_id>/", views.lead_detail, name="lead_detail"),
    path("leads/<int:lead_id>/status/", views.lead_change_status, name="lead_change_status"),
    path("leads/<int:lead_id>/convert/", views.lead_convert_to_student, name="lead_convert_to_student"),

    # Студенты
    path("students/", views.students_list, name="students_list"),
    path("students/new/", views.student_create, name="student_create"),
    path('students/<int:pk>/', views.student_detail, name='student_detail'),
    path('students/<int:pk>/status/', views.student_change_status, name='student_change_status'),
    path('tariffs/', views.tariffs_list, name='tariffs_list'),
    path('tariffs/new/', views.tariff_create, name='tariff_create'),
    path('payments/', views.payments_list, name='payments_list'),
    path('payments/new/', views.payment_create, name='payment_create'),
    path('expenses/', views.expenses_list, name='expenses_list'),
    path('expenses/new/', views.expense_create, name='expense_create'),
    path('reports/finance/', views.finance_report, name='finance_report'),
]