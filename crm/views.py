from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum
from django.shortcuts import render, redirect, get_object_or_404
from datetime import date, timedelta
from notifications.services import notify_admins

from crm.forms import LeadForm, TariffForm, PaymentForm, ExpenseForm
from crm.models import Lead, LeadInteraction, Student, Tariff, Payment, Expense


@login_required(login_url="users:login")
def leads_list(request):
    """Список лидов с группировкой по статусам (воронка)."""

    status_filter = request.GET.get("status", "")
    search_query = request.GET.get("q", "").strip()

    leads = Lead.objects.all().select_related("assigned_to")

    if status_filter:
        leads = leads.filter(status=status_filter)

    if search_query:
        leads = leads.filter(
            Q(name__icontains=search_query) | Q(phone__icontains=search_query)
        )

    funnel_stats = {}
    for status_value, status_label in Lead.Status.choices:
        funnel_stats[status_value] = {
            "label": status_label,
            "count": Lead.objects.filter(status=status_value).count(),
        }

    context = {
        "leads": leads,
        "funnel_stats": funnel_stats,
        "current_status": status_filter,
        "search_query": search_query,
        "total_count": Lead.objects.count(),
    }
    return render(request, "crm/leads_list.html", context)


@login_required(login_url="users:login")
def lead_create(request):
    """Создание нового лида."""

    if request.method == "POST":
        form = LeadForm(request.POST)
        if form.is_valid():
            lead = form.save()
            notify_admins(
                notification_type='new_lead',
                title='Новый лид',
                message=f'Поступил новый лид: {lead.name}, {lead.phone}',
                link=f'/crm/leads/{lead.pk}/',
            )
            messages.success(request, "Лид успешно создан")
            return redirect("crm:leads_list")
    else:
        form = LeadForm()



    context = {
        "form": form,
    }
    return render(request, "crm/lead_form.html", context)

@login_required(login_url="users:login")
def lead_detail(request, lead_id):
    """Карточка лида: данные, история взаимодействий, форма нового взаимодействия."""
    from django.shortcuts import get_object_or_404
    from crm.forms import LeadInteractionForm

    lead = get_object_or_404(Lead, id=lead_id)

    if request.method == "POST":
        form = LeadInteractionForm(request.POST)
        if form.is_valid():
            interaction = form.save(commit=False)
            interaction.lead = lead
            interaction.created_by = request.user
            interaction.save()
            messages.success(request, "Взаимодействие добавлено")
            return redirect("crm:lead_detail", lead_id=lead.id)
    else:
        form = LeadInteractionForm()

    context = {
        "lead": lead,
        "interactions": lead.interactions.all().select_related("created_by"),
        "form": form,
        "statuses": Lead.Status.choices,
    }
    return render(request, "crm/lead_detail.html", context)


@login_required(login_url="users:login")
def lead_change_status(request, lead_id):
    """Быстрая смена статуса лида."""
    from django.shortcuts import get_object_or_404

    lead = get_object_or_404(Lead, id=lead_id)
    new_status = request.POST.get("status")

    valid_statuses = [s[0] for s in Lead.Status.choices]
    if new_status in valid_statuses:
        lead.status = new_status
        lead.save()
        messages.success(request, f"Статус изменён на «{lead.get_status_display()}»")

    return redirect("crm:lead_detail", lead_id=lead.id)


@login_required(login_url="users:login")
def lead_convert_to_student(request, lead_id):
    """Конвертирует лида в студента: создаёт User + Student, лид переводит в 'studying'."""
    from users.models import User
    from django.utils.crypto import get_random_string

    lead = get_object_or_404(Lead, id=lead_id)

    # Конверсия только для лидов со статусом "Оплатил"
    if lead.status != Lead.Status.PAID:
        messages.error(
            request,
            'Конверсия возможна только для лидов со статусом «Оплатил».'
        )
        return redirect('crm:lead_detail', lead_id=lead.id)

    # Проверяем, не существует ли уже User с таким телефоном
    if User.objects.filter(phone=lead.phone).exists():
        messages.error(
            request,
            f'Пользователь с телефоном {lead.phone} уже существует. '
            'Возможно, этот лид уже был сконвертирован.'
        )
        return redirect('crm:lead_detail', lead_id=lead.id)

    # Разбираем ФИО лида на first_name и last_name
    name_parts = lead.name.strip().split(maxsplit=1)
    if len(name_parts) == 2:
        last_name, first_name = name_parts[0], name_parts[1]
    else:
        last_name, first_name = '', name_parts[0]

    # Генерируем временный пароль (админ потом сменит вручную)
    temp_password = get_random_string(length=10)

    # 1. Создаём пользователя с ролью "студент"
    user = User.objects.create_user(
        phone=lead.phone,
        password=temp_password,
        first_name=first_name,
        last_name=last_name,
        role=User.Role.STUDENT,
    )

    # 2. Создаём профиль студента (направление/группа задаются позже в карточке)
    student = Student.objects.create(
        user=user,
        enrollment_date=date.today(),
        teacher_notes=f'Сконвертирован из лида #{lead.id}. Заметки лида: {lead.notes or "—"}',
    )

    # 3. Переводим лид в статус "Учится"
    lead.status = Lead.Status.STUDYING
    lead.save()

    messages.success(
        request,
        f'Лид сконвертирован в студента. Временный пароль: {temp_password} '
        '(сообщите студенту и попросите сменить).'
    )
    return redirect('crm:student_detail', pk=student.pk)

@login_required(login_url="users:login")
def students_list(request):
    """Список студентов с фильтрами."""
    from crm.models import Student
    from lms.models import Direction, Group

    status_filter = request.GET.get("status", "")
    direction_filter = request.GET.get("direction", "")
    group_filter = request.GET.get("group", "")
    search_query = request.GET.get("q", "").strip()

    students = Student.objects.select_related("user", "group", "direction").all()

    if status_filter:
        students = students.filter(status=status_filter)
    if direction_filter:
        students = students.filter(direction_id=direction_filter)
    if group_filter:
        students = students.filter(group_id=group_filter)
    if search_query:
        students = students.filter(
            Q(user__first_name__icontains=search_query)
            | Q(user__last_name__icontains=search_query)
            | Q(user__phone__icontains=search_query)
        )

    # Статистика по статусам
    status_stats = {}
    for value, label in Student.Status.choices:
        status_stats[value] = {
            "label": label,
            "count": Student.objects.filter(status=value).count(),
        }

    context = {
        "students": students,
        "status_stats": status_stats,
        "directions": Direction.objects.filter(is_active=True),
        "groups": Group.objects.filter(status="active"),
        "current_status": status_filter,
        "current_direction": direction_filter,
        "current_group": group_filter,
        "search_query": search_query,
        "total_count": Student.objects.count(),
    }
    return render(request, "crm/students_list.html", context)


@login_required(login_url="users:login")
def student_create(request):
    """Создание студента: сначала User, потом Student."""
    from crm.forms import StudentCreateForm
    from crm.models import Student
    from users.models import User

    if request.method == "POST":
        form = StudentCreateForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data

            # 1. Создаём пользователя с ролью "студент"
            user = User.objects.create_user(
                phone=data["phone"],
                password=data["password"],
                first_name=data["first_name"],
                last_name=data["last_name"],
                role=User.Role.STUDENT,
            )

            # 2. Создаём профиль студента
            Student.objects.create(
                user=user,
                direction=data.get("direction"),
                group=data.get("group"),
                enrollment_date=data.get("enrollment_date"),
                teacher_notes=data.get("teacher_notes", ""),
            )

            messages.success(request, f"Студент {user.last_name} {user.first_name} создан")
            return redirect("crm:students_list")
    else:
        form = StudentCreateForm()

    context = {
        "form": form,
    }
    return render(request, "crm/student_form.html", context)

@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    payments = student.payments.all().order_by('-payment_date')
    group_students = student.groupstudent_set.all() if hasattr(student, 'groupstudent_set') else []

    context = {
        'student': student,
        'payments': payments,
        'group_students': group_students,
    }
    return render(request, 'crm/student_detail.html', context)



@login_required
def student_change_status(request, pk):
    """Смена статуса студента (active / frozen / completed / expelled)."""
    if request.method != 'POST':
        return redirect('crm:student_detail', pk=pk)

    student = get_object_or_404(Student, pk=pk)
    new_status = request.POST.get('status')

    valid_statuses = [s[0] for s in Student.Status.choices]
    if new_status in valid_statuses:
        student.status = new_status
        student.save()
        messages.success(
            request,
            f'Статус студента изменён на «{student.get_status_display()}»'
        )
    else:
        messages.error(request, 'Некорректный статус')

    return redirect('crm:student_detail', pk=pk)

@login_required
def tariffs_list(request):
    tariffs = Tariff.objects.all().order_by('-is_active', 'name')
    context = {
        'tariffs': tariffs,
    }
    return render(request, 'crm/tariffs_list.html', context)


@login_required
def tariff_create(request):
    if request.method == 'POST':
        form = TariffForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Тариф успешно создан')
            return redirect('crm:tariffs_list')
    else:
        form = TariffForm()

    context = {
        'form': form,
    }
    return render(request, 'crm/tariff_form.html', context)


@login_required
def payments_list(request):
    payments = Payment.objects.select_related('student__user', 'tariff').order_by('-payment_date')
    context = {
        'payments': payments,
    }
    return render(request, 'crm/payments_list.html', context)


@login_required
def payment_create(request):
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.recorded_by = request.user
            payment.save()
            messages.success(request, 'Оплата успешно создана')
            return redirect('crm:payments_list')
    else:
        form = PaymentForm()

    context = {
        'form': form,
    }
    return render(request, 'crm/payment_form.html', context)


@login_required
def expenses_list(request):
    expenses = Expense.objects.select_related('recorded_by').order_by('-date')
    context = {
        'expenses': expenses,
    }
    return render(request, 'crm/expenses_list.html', context)


@login_required
def expense_create(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.recorded_by = request.user
            expense.save()
            messages.success(request, 'Расход успешно создан')
            return redirect('crm:expenses_list')
    else:
        form = ExpenseForm()

    context = {
        'form': form,
    }
    return render(request, 'crm/expense_form.html', context)


@login_required
def finance_report(request):
    # Берём даты из GET-параметров; если их нет — текущий месяц
    today = date.today()
    default_start = today.replace(day=1)
    default_end = today

    start_str = request.GET.get('start')
    end_str = request.GET.get('end')

    try:
        start_date = date.fromisoformat(start_str) if start_str else default_start
    except ValueError:
        start_date = default_start

    try:
        end_date = date.fromisoformat(end_str) if end_str else default_end
    except ValueError:
        end_date = default_end

    # Оплаты за период
    payments_qs = Payment.objects.filter(payment_date__gte=start_date, payment_date__lte=end_date)
    revenue_total = payments_qs.aggregate(total=Sum('amount'))['total'] or 0

    # Выручка по направлениям
    revenue_by_direction = (
        payments_qs
        .values('tariff__direction__name')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )

    # Расходы за период
    expenses_qs = Expense.objects.filter(date__gte=start_date, date__lte=end_date)
    expenses_total = expenses_qs.aggregate(total=Sum('amount'))['total'] or 0

    # Расходы по категориям
    expenses_by_category = (
        expenses_qs
        .values('category')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )

    # Подставляем человеческие названия категорий
    category_labels = dict(Expense.Category.choices)
    expenses_by_category_list = [
        {
            'label': category_labels.get(item['category'], item['category']),
            'total': item['total'],
        }
        for item in expenses_by_category
    ]

    profit = revenue_total - expenses_total

    context = {
        'start_date': start_date,
        'end_date': end_date,
        'revenue_total': revenue_total,
        'expenses_total': expenses_total,
        'profit': profit,
        'revenue_by_direction': revenue_by_direction,
        'expenses_by_category': expenses_by_category_list,
    }
    return render(request, 'crm/finance_report.html', context)