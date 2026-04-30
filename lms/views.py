from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from notifications.services import notify_admins, notify

from lms.forms import GroupForm, GroupStudentForm, HomeworkSubmissionForm, HomeworkReviewForm
from lms.models import Group, Lesson, Direction, Attendance, LessonLog, Homework, HomeworkSubmission, HomeworkReview


@login_required
def groups_list(request):
    groups = Group.objects.select_related('direction', 'teacher').order_by('-status', 'name')
    context = {
        'groups': groups,
    }
    return render(request, 'lms/groups_list.html', context)


@login_required
def group_create(request):
    if request.method == 'POST':
        form = GroupForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Группа успешно создана')
            return redirect('lms:groups_list')
    else:
        form = GroupForm()

    context = {
        'form': form,
    }
    return render(request, 'lms/group_form.html', context)


@login_required
def group_detail(request, pk):
    group = get_object_or_404(
        Group.objects.select_related('direction', 'teacher', 'current_lesson'),
        pk=pk
    )
    students_links = group.students_links.select_related('student').order_by('student__first_name')

    context = {
        'group': group,
        'students_links': students_links,
    }
    return render(request, 'lms/group_detail.html', context)


@login_required
def group_add_student(request, pk):
    group = get_object_or_404(Group, pk=pk)

    if request.method == 'POST':
        form = GroupStudentForm(request.POST, group=group)
        if form.is_valid():
            group_student = form.save(commit=False)
            group_student.group = group
            group_student.save()
            messages.success(request, 'Студент зачислен в группу')
            return redirect('lms:group_detail', pk=group.pk)
    else:
        form = GroupStudentForm(group=group)

    context = {
        'form': form,
        'group': group,
    }
    return render(request, 'lms/group_add_student.html', context)


@login_required
def lessons_list(request):
    directions = Direction.objects.all().order_by('name')

    # Фильтр по направлению (через GET-параметр ?direction=<id>)
    direction_id = request.GET.get('direction')
    lessons = Lesson.objects.select_related('direction').order_by('direction__name', 'number')

    if direction_id:
        lessons = lessons.filter(direction_id=direction_id)

    context = {
        'directions': directions,
        'lessons': lessons,
        'selected_direction': direction_id,
    }
    return render(request, 'lms/lessons_list.html', context)


@login_required
def lesson_detail(request, pk):
    lesson = get_object_or_404(Lesson.objects.select_related('direction'), pk=pk)
    context = {
        'lesson': lesson,
    }
    return render(request, 'lms/lesson_detail.html', context)


@login_required
def group_set_lesson(request, pk):
    """Назначить текущий урок группе (выбор из выпадающего списка)."""
    group = get_object_or_404(Group, pk=pk)
    lessons = Lesson.objects.filter(direction=group.direction).order_by('number')

    if request.method == 'POST':
        lesson_id = request.POST.get('lesson_id')
        if lesson_id:
            lesson = get_object_or_404(Lesson, pk=lesson_id, direction=group.direction)
            group.current_lesson = lesson
            group.save()
            messages.success(request, f'Текущий урок изменён: №{lesson.number} — {lesson.title_ru}')
            return redirect('lms:group_detail', pk=group.pk)

    context = {
        'group': group,
        'lessons': lessons,
    }
    return render(request, 'lms/group_set_lesson.html', context)


@login_required
def group_next_lesson(request, pk):
    """Перейти к следующему уроку (по номеру)."""
    group = get_object_or_404(Group, pk=pk)

    if not group.current_lesson:
        messages.error(request, 'Сначала назначьте текущий урок')
        return redirect('lms:group_detail', pk=group.pk)

    # Ищем урок с номером больше текущего, но в том же направлении
    next_lesson = (
        Lesson.objects
        .filter(direction=group.direction, number__gt=group.current_lesson.number)
        .order_by('number')
        .first()
    )

    if next_lesson:
        group.current_lesson = next_lesson
        group.save()
        messages.success(request, f'Группа перешла к уроку №{next_lesson.number} — {next_lesson.title_ru}')
    else:
        messages.info(request, 'Это был последний урок в направлении')

    return redirect('lms:group_detail', pk=group.pk)



@login_required
def group_conduct_lesson(request, pk):
    """Страница проведения текущего урока: сценарий + посещаемость."""
    group = get_object_or_404(
        Group.objects.select_related('direction', 'teacher', 'current_lesson'),
        pk=pk
    )

    # Если у группы нет текущего урока — отправляем назад с подсказкой
    if not group.current_lesson:
        messages.error(request, 'Сначала назначьте текущий урок группе')
        return redirect('lms:group_detail', pk=group.pk)

    students_links = group.students_links.select_related('student').order_by('student__first_name')
    lesson = group.current_lesson

    if request.method == 'POST':
        from datetime import date as date_cls
        lesson_date = date_cls.today()
        teacher_comment = request.POST.get('teacher_comment', '').strip()

        # Создаём LessonLog (запись о проведённом уроке)
        # Создаём LessonLog (запись о проведённом уроке)
        from django.utils import timezone
        LessonLog.objects.create(
            group=group,
            lesson=lesson,
            conducted_at=timezone.now(),
            teacher_comment=teacher_comment,
        )

        # Создаём записи посещаемости для каждого студента
        for link in students_links:
            status = request.POST.get(f'status_{link.student.id}', 'present')
            Attendance.objects.update_or_create(
                group=group,
                student=link.student,
                lesson=lesson,
                date=lesson_date,
                defaults={'status': status},
            )

        # Авто-переход на следующий урок (по тому же принципу, что и group_next_lesson)
        next_lesson = (
            Lesson.objects
            .filter(direction=group.direction, number__gt=lesson.number)
            .order_by('number')
            .first()
        )
        if next_lesson:
            group.current_lesson = next_lesson
            group.save()
            messages.success(
                request,
                f'Урок №{lesson.number} проведён. Группа перешла к уроку №{next_lesson.number}.'
            )
        else:
            messages.success(request, f'Урок №{lesson.number} проведён. Это был последний урок.')

        return redirect('lms:group_detail', pk=group.pk)

    context = {
        'group': group,
        'lesson': lesson,
        'students_links': students_links,
        'status_choices': Attendance.Status.choices,
    }
    return render(request, 'lms/group_conduct_lesson.html', context)


@login_required
def submissions_list(request):
    """Список сданных работ — что нужно проверить."""
    submissions = (
        HomeworkSubmission.objects
        .select_related('homework__lesson__direction', 'student')
        .order_by('-submitted_at', '-created_at')
    )

    # Фильтр по статусу через GET (?status=on_review)
    status_filter = request.GET.get('status')
    if status_filter:
        submissions = submissions.filter(status=status_filter)

    context = {
        'submissions': submissions,
        'status_choices': HomeworkSubmission.Status.choices,
        'selected_status': status_filter,
    }
    return render(request, 'lms/submissions_list.html', context)


@login_required
def submission_review(request, pk):
    """Карточка проверки одной работы."""
    submission = get_object_or_404(
        HomeworkSubmission.objects.select_related(
            'homework__lesson__direction', 'student'
        ),
        pk=pk
    )
    # Получаем существующую проверку (если есть) или создаём пустую для формы
    existing_review = HomeworkReview.objects.filter(submission=submission).first()

    if request.method == 'POST':
        form = HomeworkReviewForm(request.POST, instance=existing_review)
        if form.is_valid():
            review = form.save(commit=False)
            review.submission = submission
            review.reviewed_by = request.user
            review.save()

            # Меняем статус работы в зависимости от оценки
            if review.grade in ('done', 'excellent', 'partial'):
                submission.status = HomeworkSubmission.Status.ACCEPTED
            else:  # not_submitted
                submission.status = HomeworkSubmission.Status.REWORK
            submission.save()
            # Уведомление студенту, что ДЗ проверено
            grade_display = review.get_grade_display()
            notify(
                recipient=submission.student,
                notification_type='homework_reviewed',
                title='ДЗ проверено',
                message=f'Ваше ДЗ по уроку «{submission.homework.lesson.title_ru}» проверено. Оценка: {grade_display}',
                link=f'/lms/homework/{submission.homework.pk}/submit/',
            )

            messages.success(request, 'Проверка сохранена')
            return redirect('lms:submissions_list')
    else:
        form = HomeworkReviewForm(instance=existing_review)

    context = {
        'submission': submission,
        'review': existing_review,
        'form': form,
    }
    return render(request, 'lms/submission_review.html', context)

@login_required
def my_homework_list(request):
    """Список ДЗ для студента: домашки из всех уроков всех групп, где он состоит."""
    # Группы студента
    user = request.user
    group_ids = user.group_links.values_list('group_id', flat=True)

    # ДЗ для уроков всех направлений этих групп (упрощённо: все ДЗ этих направлений)
    direction_ids = Group.objects.filter(id__in=group_ids).values_list('direction_id', flat=True)
    homeworks = (
        Homework.objects
        .select_related('lesson__direction')
        .filter(lesson__direction_id__in=direction_ids)
        .order_by('lesson__direction__name', 'lesson__number')
    )

    # Уже сделанные сдачи студента
    my_submissions = {
        sub.homework_id: sub
        for sub in HomeworkSubmission.objects
            .filter(student=user)
            .select_related('review')
    }

    # Собираем удобный список для шаблона
    items = []
    for hw in homeworks:
        items.append({
            'homework': hw,
            'submission': my_submissions.get(hw.id),
        })

    context = {
        'items': items,
    }
    return render(request, 'lms/my_homework_list.html', context)


@login_required
def homework_submit(request, pk):
    """Карточка ДЗ для студента: описание + форма сдачи."""
    homework = get_object_or_404(
        Homework.objects.select_related('lesson__direction'),
        pk=pk
    )

    # Существующая сдача (если уже сдавал) — будем редактировать её
    existing = HomeworkSubmission.objects.filter(
        homework=homework, student=request.user
    ).first()

    if request.method == 'POST':
        form = HomeworkSubmissionForm(request.POST, request.FILES, instance=existing)
        if form.is_valid():
            from django.utils import timezone
            submission = form.save(commit=False)
            submission.homework = homework
            submission.student = request.user
            submission.status = HomeworkSubmission.Status.ON_REVIEW
            submission.submitted_at = timezone.now()
            submission.save()
            # Уведомление админам/преподавателям о сдаче ДЗ
            student_name = f'{request.user.first_name} {request.user.last_name}'.strip()
            notify_admins(
                notification_type='homework_assigned',
                title='Сдано ДЗ на проверку',
                message=f'{student_name} сдал работу по уроку «{homework.lesson.title_ru}»',
                link=f'/lms/submissions/{submission.pk}/review/',
            )
            messages.success(request, 'Работа отправлена на проверку')
            return redirect('lms:my_homework_list')
    else:
        form = HomeworkSubmissionForm(instance=existing)

    context = {
        'homework': homework,
        'submission': existing,
        'form': form,
    }
    return render(request, 'lms/homework_submit.html', context)