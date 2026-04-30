from datetime import date, timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from django.shortcuts import render

from crm.models import Lead, Student, Payment
from lms.models import Group, Direction, Attendance


@login_required
def dashboard(request):
    """Дашборд администратора: ключевые метрики центра."""
    today = date.today()
    month_start = today.replace(day=1)
    thirty_days_ago = today - timedelta(days=30)

    # === Карточки-цифры ===
    active_students_count = Student.objects.filter(status='active').count()
    active_groups_count = Group.objects.filter(status='active').count()

    # Лиды в работе: новые, связались, на пробном уроке
    leads_in_work = Lead.objects.filter(status__in=['new', 'contacted', 'trial']).count()

    # Выручка за текущий месяц
    revenue_this_month = (
        Payment.objects
        .filter(payment_date__gte=month_start, payment_date__lte=today)
        .aggregate(total=Sum('amount'))['total'] or 0
    )

    # === Воронка лидов (для графика) ===
    funnel_statuses = ['new', 'contacted', 'trial', 'paid', 'studying', 'refused']
    funnel_labels = {
        'new': 'Новые',
        'contacted': 'Связались',
        'trial': 'Пробный',
        'paid': 'Оплатил',
        'studying': 'Учится',
        'refused': 'Отказ',
    }
    leads_by_status = dict(
        Lead.objects.values_list('status').annotate(count=Count('id'))
    )
    funnel_data = [
        {'label': funnel_labels[s], 'count': leads_by_status.get(s, 0)}
        for s in funnel_statuses
    ]

    # === Студенты по направлениям (для кругового графика) ===
    # Считаем студентов через зачисления в группы
    students_by_direction = (
        Direction.objects
        .annotate(
            students_count=Count(
                'groups__students_links__student',
                distinct=True,
            )
        )
        .values('name', 'students_count')
        .order_by('-students_count')
    )

    # === Прогресс групп ===
    groups_progress = (
        Group.objects
        .filter(status='active')
        .select_related('direction', 'current_lesson')
        .order_by('direction__name', 'name')
    )

    # === Посещаемость за последние 30 дней ===
    attendance_qs = Attendance.objects.filter(date__gte=thirty_days_ago)
    total_marks = attendance_qs.count()
    present_marks = attendance_qs.filter(status='present').count()
    late_marks = attendance_qs.filter(status='late').count()
    absent_marks = attendance_qs.filter(status='absent').count()

    if total_marks > 0:
        present_pct = round(present_marks * 100 / total_marks, 1)
        late_pct = round(late_marks * 100 / total_marks, 1)
        absent_pct = round(absent_marks * 100 / total_marks, 1)
    else:
        present_pct = late_pct = absent_pct = 0

    context = {
        # Карточки
        'active_students_count': active_students_count,
        'active_groups_count': active_groups_count,
        'leads_in_work': leads_in_work,
        'revenue_this_month': revenue_this_month,

        # Графики
        'funnel_data': funnel_data,
        'students_by_direction': list(students_by_direction),

        # Прогресс групп
        'groups_progress': groups_progress,

        # Посещаемость
        'attendance_total': total_marks,
        'attendance_present_pct': present_pct,
        'attendance_late_pct': late_pct,
        'attendance_absent_pct': absent_pct,
    }
    return render(request, 'analytics/dashboard.html', context)


@login_required
def dashboard_export_excel(request):
    """Экспорт ключевых метрик дашборда в Excel-файл (.xlsx)."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from django.http import HttpResponse

    today = date.today()
    month_start = today.replace(day=1)
    thirty_days_ago = today - timedelta(days=30)

    # === Собираем данные (повторяем логику из dashboard) ===
    active_students_count = Student.objects.filter(status='active').count()
    active_groups_count = Group.objects.filter(status='active').count()
    leads_in_work = Lead.objects.filter(status__in=['new', 'contacted', 'trial']).count()
    revenue_this_month = (
        Payment.objects
        .filter(payment_date__gte=month_start, payment_date__lte=today)
        .aggregate(total=Sum('amount'))['total'] or 0
    )

    # Воронка лидов
    funnel_statuses = [
        ('new', 'Новый'),
        ('contacted', 'Связались'),
        ('trial', 'Пробный урок'),
        ('paid', 'Оплатил'),
        ('studying', 'Учится'),
        ('rejected', 'Отказ'),
    ]
    funnel_data = []
    for code, label in funnel_statuses:
        count = Lead.objects.filter(status=code).count()
        funnel_data.append((label, count))

        # Студенты по направлениям
        students_by_direction = (
            Direction.objects
            .annotate(students_count=Count('students', filter=Q(students__status='active')))
            .values('name', 'students_count')
        )

    # Посещаемость за 30 дней
    attendance_qs = Attendance.objects.filter(date__gte=thirty_days_ago)
    attendance_total = attendance_qs.count()
    attendance_present = attendance_qs.filter(status='present').count()
    attendance_late = attendance_qs.filter(status='late').count()
    attendance_absent = attendance_qs.filter(status='absent').count()

    # Прогресс групп
    groups_progress = Group.objects.filter(status='active').select_related('direction', 'current_lesson')

    # === Создаём Excel-книгу ===
    wb = Workbook()

    # Стили
    header_font = Font(name='Arial', size=12, bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='2563EB', end_color='2563EB', fill_type='solid')
    title_font = Font(name='Arial', size=14, bold=True, color='1A2744')
    center_align = Alignment(horizontal='center', vertical='center')

    # ==== Лист 1: Сводка ====
    ws1 = wb.active
    ws1.title = 'Сводка'
    ws1['A1'] = f'Сводка дашборда на {today.strftime("%d.%m.%Y")}'
    ws1['A1'].font = title_font
    ws1.merge_cells('A1:B1')

    ws1['A3'] = 'Метрика'
    ws1['B3'] = 'Значение'
    ws1['A3'].font = header_font
    ws1['B3'].font = header_font
    ws1['A3'].fill = header_fill
    ws1['B3'].fill = header_fill

    summary = [
        ('Активных студентов', active_students_count),
        ('Активных групп', active_groups_count),
        ('Лидов в работе', leads_in_work),
        ('Выручка за текущий месяц (сом)', revenue_this_month),
    ]
    for i, (label, value) in enumerate(summary, start=4):
        ws1.cell(row=i, column=1, value=label)
        ws1.cell(row=i, column=2, value=value)

    ws1.column_dimensions['A'].width = 35
    ws1.column_dimensions['B'].width = 20

    # ==== Лист 2: Воронка лидов ====
    ws2 = wb.create_sheet('Воронка лидов')
    ws2['A1'] = 'Воронка лидов'
    ws2['A1'].font = title_font
    ws2.merge_cells('A1:B1')

    ws2['A3'] = 'Статус'
    ws2['B3'] = 'Количество'
    ws2['A3'].font = header_font
    ws2['B3'].font = header_font
    ws2['A3'].fill = header_fill
    ws2['B3'].fill = header_fill

    for i, (label, count) in enumerate(funnel_data, start=4):
        ws2.cell(row=i, column=1, value=label)
        ws2.cell(row=i, column=2, value=count)

    ws2.column_dimensions['A'].width = 25
    ws2.column_dimensions['B'].width = 15

    # ==== Лист 3: Студенты по направлениям ====
    ws3 = wb.create_sheet('Направления')
    ws3['A1'] = 'Активные студенты по направлениям'
    ws3['A1'].font = title_font
    ws3.merge_cells('A1:B1')

    ws3['A3'] = 'Направление'
    ws3['B3'] = 'Студентов'
    ws3['A3'].font = header_font
    ws3['B3'].font = header_font
    ws3['A3'].fill = header_fill
    ws3['B3'].fill = header_fill

    row_idx = 4
    for d in students_by_direction:
        ws3.cell(row=row_idx, column=1, value=d['name'])
        ws3.cell(row=row_idx, column=2, value=d['students_count'])
        row_idx += 1

    ws3.column_dimensions['A'].width = 25
    ws3.column_dimensions['B'].width = 15

    # ==== Лист 4: Посещаемость ====
    ws4 = wb.create_sheet('Посещаемость')
    ws4['A1'] = f'Посещаемость за 30 дней (с {thirty_days_ago.strftime("%d.%m.%Y")})'
    ws4['A1'].font = title_font
    ws4.merge_cells('A1:C1')

    ws4['A3'] = 'Статус'
    ws4['B3'] = 'Количество'
    ws4['C3'] = 'Процент'
    ws4['A3'].font = header_font
    ws4['B3'].font = header_font
    ws4['C3'].font = header_font
    ws4['A3'].fill = header_fill
    ws4['B3'].fill = header_fill
    ws4['C3'].fill = header_fill

    def pct(part):
        return round(part / attendance_total * 100, 1) if attendance_total > 0 else 0

    attendance_rows = [
        ('Присутствовал', attendance_present, pct(attendance_present)),
        ('Опоздал', attendance_late, pct(attendance_late)),
        ('Отсутствовал', attendance_absent, pct(attendance_absent)),
    ]
    for i, (label, count, percent) in enumerate(attendance_rows, start=4):
        ws4.cell(row=i, column=1, value=label)
        ws4.cell(row=i, column=2, value=count)
        ws4.cell(row=i, column=3, value=f'{percent}%')

    ws4.cell(row=8, column=1, value='Всего отметок:')
    ws4.cell(row=8, column=2, value=attendance_total)
    ws4.cell(row=8, column=1).font = Font(bold=True)

    ws4.column_dimensions['A'].width = 25
    ws4.column_dimensions['B'].width = 15
    ws4.column_dimensions['C'].width = 15

    # ==== Лист 5: Прогресс групп ====
    ws5 = wb.create_sheet('Прогресс групп')
    ws5['A1'] = 'Прогресс активных групп'
    ws5['A1'].font = title_font
    ws5.merge_cells('A1:C1')

    ws5['A3'] = 'Группа'
    ws5['B3'] = 'Направление'
    ws5['C3'] = 'Текущий урок'
    ws5['A3'].font = header_font
    ws5['B3'].font = header_font
    ws5['C3'].font = header_font
    ws5['A3'].fill = header_fill
    ws5['B3'].fill = header_fill
    ws5['C3'].fill = header_fill

    for i, g in enumerate(groups_progress, start=4):
        ws5.cell(row=i, column=1, value=g.name)
        ws5.cell(row=i, column=2, value=g.direction.name)
        if g.current_lesson:
            lesson_text = f'№{g.current_lesson.number} — {g.current_lesson.title_ru}'
        else:
            lesson_text = 'не начат'
        ws5.cell(row=i, column=3, value=lesson_text)

    ws5.column_dimensions['A'].width = 25
    ws5.column_dimensions['B'].width = 20
    ws5.column_dimensions['C'].width = 50

    # === Отдаём файл ===
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    filename = f'dashboard_{today.strftime("%Y-%m-%d")}.xlsx'
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    wb.save(response)
    return response