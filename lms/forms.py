from django import forms
from lms.models import Group, GroupStudent, HomeworkSubmission, HomeworkReview


class GroupForm(forms.ModelForm):
    class Meta:
        model = Group
        fields = ['name', 'direction', 'teacher', 'max_students', 'status']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Например: Python — вечерняя',
            }),
            'direction': forms.Select(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
            }),
            'teacher': forms.Select(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
            }),
            'max_students': forms.NumberInput(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
                'min': '1',
                'max': '30',
            }),
            'status': forms.Select(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
            }),
        }
        labels = {
            'name': 'Название группы',
            'direction': 'Направление',
            'teacher': 'Преподаватель',
            'max_students': 'Макс. студентов',
            'status': 'Статус',
        }


class GroupStudentForm(forms.ModelForm):
    class Meta:
        model = GroupStudent
        fields = ['student']
        widgets = {
            'student': forms.Select(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
            }),
        }
        labels = {
            'student': 'Студент',
        }

    def __init__(self, *args, **kwargs):
        # Принимаем группу из view, чтобы исключить уже зачисленных студентов
        group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)

        # Импортируем модель пользователя внутри метода (чтобы избежать кругового импорта)
        from django.contrib.auth import get_user_model
        User = get_user_model()

        # Только пользователи с ролью 'student'
        qs = User.objects.filter(role='student')

        if group is not None:
            # Исключаем студентов, которые уже в этой группе
            already_in_group = group.students_links.values_list('student_id', flat=True)
            qs = qs.exclude(id__in=already_in_group)

        self.fields['student'].queryset = qs.order_by('first_name', 'last_name')


class HomeworkSubmissionForm(forms.ModelForm):
    """Форма сдачи ДЗ студентом: текст, файл и/или ссылка."""
    class Meta:
        model = HomeworkSubmission
        fields = ['content', 'file', 'link']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
                'rows': '6',
                'placeholder': 'Напишите свой ответ или решение...',
            }),
            'file': forms.ClearableFileInput(attrs={
                'class': 'w-full text-sm text-gray-700',
            }),
            'link': forms.URLInput(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'https://github.com/... или другая ссылка',
            }),
        }
        labels = {
            'content': 'Текст ответа',
            'file': 'Файл (код, скриншот, документ)',
            'link': 'Ссылка',
        }

    def clean(self):
        # Должно быть заполнено хотя бы одно из трёх полей
        cleaned = super().clean()
        content = cleaned.get('content', '').strip()
        file = cleaned.get('file')
        link = cleaned.get('link', '').strip()

        if not content and not file and not link:
            raise forms.ValidationError(
                'Заполните хотя бы одно из полей: текст ответа, файл или ссылка.'
            )
        return cleaned


class HomeworkReviewForm(forms.ModelForm):
    """Форма проверки ДЗ преподавателем."""
    class Meta:
        model = HomeworkReview
        fields = ['grade', 'comment']
        widgets = {
            'grade': forms.Select(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
            }),
            'comment': forms.Textarea(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500',
                'rows': '4',
                'placeholder': 'Комментарий для студента...',
            }),
        }
        labels = {
            'grade': 'Оценка',
            'comment': 'Комментарий',
        }