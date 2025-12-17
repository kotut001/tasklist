from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
from django.http import HttpResponse
from django.utils import timezone
from django.contrib import messages
import csv

from .models import Task
from .forms import TaskForm


@login_required
def dashboard(request):
    query = request.GET.get('q', '')
    status = request.GET.get('status', 'all')

    tasks = Task.objects.filter(user=request.user)

    if query:
        tasks = tasks.filter(title__icontains=query)

    if status == 'completed':
        tasks = tasks.filter(is_completed=True)
    elif status == 'pending':
        tasks = tasks.filter(is_completed=False)

    total = tasks.count()
    completed = tasks.filter(is_completed=True).count()
    pending = tasks.filter(is_completed=False).count()
    overdue = tasks.filter(is_completed=False, due_date__lt=timezone.now()).count()

    context = {
        'tasks': tasks.order_by('is_completed', 'due_date'),
        'total': total,
        'completed': completed,
        'pending': pending,
        'overdue': overdue,
        'query': query,
        'status': status,
        'now': timezone.now()
    }
    return render(request, 'tasks/dashboard.html', context)


@login_required
def add_task(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            return redirect('dashboard')
    else:
        form = TaskForm()
    return render(request, 'tasks/add_task.html', {'form': form})


@login_required
def edit_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)

    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = TaskForm(instance=task)

    return render(request, 'tasks/edit_task.html', {'form': form})


@login_required
def complete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.is_completed = True
    task.save()
    return redirect('dashboard')


@login_required
def delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.delete()
    return redirect('dashboard')


@login_required
def export_tasks(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="tasks.csv"'

    writer = csv.writer(response)
    writer.writerow(['Title', 'Description', 'Due Date', 'Priority', 'Completed'])

    tasks = Task.objects.filter(user=request.user)
    for task in tasks:
        writer.writerow([
            task.title,
            task.description,
            task.due_date,
            task.get_priority_display(),
            task.is_completed
        ])

    return response


def register_user(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login_user')
    else:
        form = UserCreationForm()
    return render(request, 'tasks/register.html', {'form': form})


def login_user(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'tasks/login.html', {'form': form})


def logout_user(request):
    logout(request)
    return redirect('login_user')

def admin_dashboard(request):
    from django.contrib.auth.models import User
    from django.utils import timezone
    from .models import Task

    users = User.objects.count()
    total_tasks = Task.objects.count()
    completed = Task.objects.filter(is_completed=True).count()
    overdue = Task.objects.filter(is_completed=False, due_date__lt=timezone.now()).count()

    return render(request, 'tasks/admin_dashboard.html', {
        'users': users,
        'total_tasks': total_tasks,
        'completed': completed,
        'overdue': overdue
    })



