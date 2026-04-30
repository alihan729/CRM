from django.urls import path

from lms import views

app_name = 'lms'

urlpatterns = [
    path('groups/', views.groups_list, name='groups_list'),
    path('groups/new/', views.group_create, name='group_create'),
    path('groups/<int:pk>/', views.group_detail, name='group_detail'),
    path('groups/<int:pk>/add-student/', views.group_add_student, name='group_add_student'),
    path('lessons/', views.lessons_list, name='lessons_list'),
    path('lessons/<int:pk>/', views.lesson_detail, name='lesson_detail'),
    path('groups/<int:pk>/set-lesson/', views.group_set_lesson, name='group_set_lesson'),
    path('groups/<int:pk>/next-lesson/', views.group_next_lesson, name='group_next_lesson'),
    path('groups/<int:pk>/conduct/', views.group_conduct_lesson, name='group_conduct_lesson'),
    path('submissions/', views.submissions_list, name='submissions_list'),
    path('submissions/<int:pk>/review/', views.submission_review, name='submission_review'),
    path('my-homework/', views.my_homework_list, name='my_homework_list'),
    path('homework/<int:pk>/submit/', views.homework_submit, name='homework_submit'),
]