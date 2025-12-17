from django import forms
from .models import Task, Category
from django.utils import timezone

class TaskForm(forms.ModelForm):
    due_date = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
    )

    class Meta:
        model = Task
        fields = ['title', 'description', 'due_date', 'priority']

    def clean_due_date(self):
        due_date = self.cleaned_data['due_date']
        if due_date < timezone.now():
            raise forms.ValidationError("Due date cannot be in the past.")
        return due_date
