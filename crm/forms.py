from django import forms

from crm.models import Lead, LeadInteraction, Tariff, Payment, Expense


class LeadForm(forms.ModelForm):
    """Форма создания и редактирования лида."""

    class Meta:
        model = Lead
        fields = ["name", "phone", "child_age", "source", "status", "assigned_to", "notes"]
        widgets = {
            "name": forms.TextInput(attrs={
                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent",
                "placeholder": "Имя и фамилия",
            }),
            "phone": forms.TextInput(attrs={
                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent",
                "placeholder": "+996700123456",
            }),
            "child_age": forms.NumberInput(attrs={
                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent",
                "placeholder": "Возраст ребёнка",
                "min": 5,
                "max": 30,
            }),
            "source": forms.Select(attrs={
                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent",
            }),
            "status": forms.Select(attrs={
                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent",
            }),
            "assigned_to": forms.Select(attrs={
                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent",
            }),
            "notes": forms.Textarea(attrs={
                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent",
                "rows": 3,
                "placeholder": "Дополнительная информация",
            }),
        }


class LeadInteractionForm(forms.ModelForm):
    """Форма записи взаимодействия с лидом (звонок, сообщение, встреча)."""

    class Meta:
        model = LeadInteraction
        fields = ["type", "comment"]
        widgets = {
            "type": forms.Select(attrs={
                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent",
            }),
            "comment": forms.Textarea(attrs={
                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent",
                "rows": 3,
                "placeholder": "Что обсудили, договорились и т.д.",
            }),
        }

class StudentCreateForm(forms.Form):
    """Форма создания студента: создаёт User + Student одновременно."""

    first_name = forms.CharField(
        label="Имя",
        max_length=100,
        widget=forms.TextInput(attrs={
            "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent",
            "placeholder": "Например: Айбек",
        }),
    )
    last_name = forms.CharField(
        label="Фамилия",
        max_length=100,
        widget=forms.TextInput(attrs={
            "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent",
            "placeholder": "Например: Иманов",
        }),
    )
    phone = forms.CharField(
        label="Телефон",
        max_length=20,
        widget=forms.TextInput(attrs={
            "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent",
            "placeholder": "+996700123456",
        }),
    )
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(attrs={
            "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent",
            "placeholder": "Придумайте пароль для входа",
        }),
    )

    direction = forms.ModelChoiceField(
        label="Направление",
        queryset=None,
        required=False,
        empty_label="— не выбрано —",
        widget=forms.Select(attrs={
            "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent",
        }),
    )
    group = forms.ModelChoiceField(
        label="Группа",
        queryset=None,
        required=False,
        empty_label="— не выбрано —",
        widget=forms.Select(attrs={
            "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent",
        }),
    )
    enrollment_date = forms.DateField(
        label="Дата зачисления",
        required=False,
        widget=forms.DateInput(attrs={
            "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent",
            "type": "date",
        }),
    )
    teacher_notes = forms.CharField(
        label="Заметки",
        required=False,
        widget=forms.Textarea(attrs={
            "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent",
            "rows": 3,
            "placeholder": "Дополнительная информация",
        }),
    )

    def __init__(self, *args, **kwargs):
        from lms.models import Direction, Group
        super().__init__(*args, **kwargs)
        self.fields["direction"].queryset = Direction.objects.filter(is_active=True)
        self.fields["group"].queryset = Group.objects.filter(status="active")

    def clean_phone(self):
        from users.models import User
        phone = self.cleaned_data["phone"].strip()
        if User.objects.filter(phone=phone).exists():
            raise forms.ValidationError("Пользователь с таким телефоном уже существует")
        return phone

class TariffForm(forms.ModelForm):
        class Meta:
            model = Tariff
            fields = ['name', 'kind', 'direction', 'price', 'months_covered', 'is_active']
            widgets = {
                'name': forms.TextInput(attrs={
                    'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
                    'placeholder': 'Например: Python — помесячно',
                }),
                'kind': forms.Select(attrs={
                    'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
                }),
                'direction': forms.Select(attrs={
                    'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
                }),
                'price': forms.NumberInput(attrs={
                    'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
                    'min': '0',
                    'step': '1',
                }),
                'months_covered': forms.NumberInput(attrs={
                    'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
                    'min': '1',
                }),
                'is_active': forms.CheckboxInput(attrs={
                    'class': 'w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500',
                }),
            }
            labels = {
                'name': 'Название тарифа',
                'kind': 'Тип',
                'direction': 'Направление',
                'price': 'Цена (сом)',
                'months_covered': 'Покрывает месяцев',
                'is_active': 'Активен',
            }



class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['student', 'tariff', 'amount', 'payment_type',
                  'payment_date', 'period_start', 'period_end', 'comment']
        widgets = {
            'student': forms.Select(attrs={'class': 'w-full px-3 py-2 border rounded-lg'}),
            'tariff': forms.Select(attrs={'class': 'w-full px-3 py-2 border rounded-lg'}),
            'amount': forms.NumberInput(attrs={'class': 'w-full px-3 py-2 border rounded-lg', 'min': '0'}),
            'payment_type': forms.Select(attrs={'class': 'w-full px-3 py-2 border rounded-lg'}),
            'payment_date': forms.DateInput(attrs={'class': 'w-full px-3 py-2 border rounded-lg', 'type': 'date'}),
            'period_start': forms.DateInput(attrs={'class': 'w-full px-3 py-2 border rounded-lg', 'type': 'date'}),
            'period_end': forms.DateInput(attrs={'class': 'w-full px-3 py-2 border rounded-lg', 'type': 'date'}),
            'comment': forms.Textarea(attrs={'class': 'w-full px-3 py-2 border rounded-lg', 'rows': '3'}),
        }
        labels = {
            'student': 'Студент',
            'tariff': 'Тариф',
            'amount': 'Сумма (сом)',
            'payment_type': 'Тип оплаты',
            'payment_date': 'Дата оплаты',
            'period_start': 'Период с',
            'period_end': 'Период по',
            'comment': 'Комментарий',
        }

class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['student', 'tariff', 'amount', 'payment_type',
                  'payment_date', 'period_start', 'period_end', 'comment']
        widgets = {
            'student': forms.Select(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
            }),
            'tariff': forms.Select(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
                'min': '0',
                'step': '1',
            }),
            'payment_type': forms.Select(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
            }),
            'payment_date': forms.DateInput(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
                'type': 'date',
            }),
            'period_start': forms.DateInput(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
                'type': 'date',
            }),
            'period_end': forms.DateInput(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
                'type': 'date',
            }),
            'comment': forms.Textarea(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
                'rows': '3',
            }),
        }
        labels = {
            'student': 'Студент',
            'tariff': 'Тариф',
            'amount': 'Сумма (сом)',
            'payment_type': 'Тип оплаты',
            'payment_date': 'Дата оплаты',
            'period_start': 'Период с',
            'period_end': 'Период по',
            'comment': 'Комментарий',
        }


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['category', 'amount', 'date', 'description']
        widgets = {
            'category': forms.Select(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
                'min': '0',
                'step': '1',
            }),
            'date': forms.DateInput(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
                'type': 'date',
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
                'rows': '3',
                'placeholder': 'Дополнительное описание (необязательно)',
            }),
        }
        labels = {
            'category': 'Категория',
            'amount': 'Сумма (сом)',
            'date': 'Дата',
            'description': 'Описание',
        }