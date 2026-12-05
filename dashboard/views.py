from datetime import date, timedelta
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Count, DecimalField, ExpressionWrapper, F, Q, Sum, Value
from django.db.models.functions import Coalesce
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from budget.models import BudgetAllowance, Expense
from clinical.models import ClinicalLog
from schedule.models import ClassSchedule
from tasks.models import Task
from .forms import ManagedUserForm


def landing(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    return render(request, 'landing.html')


def managed_users_for(actor):
    users = get_user_model().objects.all()
    if not actor.is_superuser:
        users = users.filter(is_superuser=False)
    return users


def require_staff(request):
    if not request.user.is_staff:
        raise PermissionDenied


def allowance_spending(queryset):
    return queryset.annotate(
        spent_total=Coalesce(
            Sum('expenses__amount'),
            Value(0),
            output_field=DecimalField(max_digits=10, decimal_places=2),
        ),
    ).annotate(
        remaining=ExpressionWrapper(
            F('amount') - F('spent_total'),
            output_field=DecimalField(max_digits=11, decimal_places=2),
        ),
    )


@login_required
def home(request):
    user = request.user
    if user.is_staff:
        users = get_user_model().objects.all()
        search_query = request.GET.get('q', '').strip()
        recent_users = users
        if search_query:
            recent_users = recent_users.filter(
                Q(username__icontains=search_query)
                | Q(first_name__icontains=search_query)
                | Q(last_name__icontains=search_query)
                | Q(email__icontains=search_query)
            )
        context = {
            'total_users': users.count(),
            'active_users': users.filter(is_active=True).count(),
            'inactive_users': users.filter(is_active=False).count(),
            'admin_count': users.filter(is_staff=True).count(),
            'user_count': users.filter(is_staff=False).count(),
            'recent_users': recent_users.order_by('-date_joined')[:5],
            'search_query': search_query,
        }
        return render(request, 'dashboard/admin.html', context)

    today = timezone.localdate()
    now = timezone.localtime()
    if 5 <= now.hour < 12:
        greeting = 'Good morning'
    elif 12 <= now.hour < 18:
        greeting = 'Good afternoon'
    else:
        greeting = 'Good evening'
    user_expenses = Expense.objects.filter(allowance__user=user)
    today_spent = user_expenses.filter(expense_date=today).aggregate(
        total=Sum('amount'),
    )['total'] or Decimal('0.00')
    month_to_date = user_expenses.filter(
        expense_date__gte=date(today.year, today.month, 1),
        expense_date__lte=today,
    )
    month_spent = month_to_date.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    category_spending = list(
        month_to_date.values('category__name').annotate(
            total=Sum('amount'),
        ).order_by('-total')
    )
    for category in category_spending:
        category['percent'] = (
            category['total'] * 100 / month_spent if month_spent else Decimal('0')
        )

    user_allowances = allowance_spending(
        BudgetAllowance.objects.filter(user=user),
    )
    dashboard_allowance = user_allowances.filter(
        start_date__lte=today,
        end_date__gte=today,
    ).order_by('-start_date', '-created_at').first()
    allowance_status = 'active'
    if dashboard_allowance is None:
        dashboard_allowance = user_allowances.filter(
            start_date__gt=today,
        ).order_by('start_date', '-created_at').first()
        allowance_status = 'upcoming'
    if dashboard_allowance is None:
        dashboard_allowance = user_allowances.order_by(
            '-end_date',
            '-created_at',
        ).first()
        allowance_status = 'previous'

    budget_summary = None
    if dashboard_allowance:
        budget_summary = {
            'allowance': dashboard_allowance,
            'status': allowance_status,
            'progress_percent': min(
                dashboard_allowance.spent_total * 100 / dashboard_allowance.amount,
                100,
            ),
            'used_percent': dashboard_allowance.spent_total * 100 / dashboard_allowance.amount,
        }
    recent_expenses = user_expenses.select_related(
        'category',
        'allowance',
    ).order_by('-expense_date', '-created_at')[:5]
    upcoming_classes = []
    for class_item in ClassSchedule.objects.filter(user=user):
        days_ahead = (class_item.day_of_week - 1 - today.weekday()) % 7
        occurrence = today + timedelta(days=days_ahead)
        if occurrence == today and class_item.start_time <= now.time():
            occurrence += timedelta(days=7)
        upcoming_classes.append({'class_item': class_item, 'date': occurrence})
    upcoming_classes.sort(key=lambda item: (item['date'], item['class_item'].start_time))
    task_now = timezone.now()
    pending_tasks = Task.objects.filter(user=user).exclude(status=Task.Status.DONE)
    task_counts = pending_tasks.aggregate(
        pending=Count('pk'),
        overdue=Count('pk', filter=Q(due_date__lt=task_now)),
    )
    upcoming_tasks = pending_tasks.filter(due_date__gte=task_now).order_by('due_date')[:5]
    recent_clinical_logs = ClinicalLog.objects.filter(user=user).order_by(
        '-duty_date', '-duty_time',
    )[:3]
    from notifications.models import Notification
    user_notifications = Notification.objects.filter(user=user)
    return render(request, 'dashboard/user.html', {
        'greeting': greeting,
        'budget_summary': budget_summary,
        'today': today,
        'today_spent': today_spent,
        'month_spent': month_spent,
        'category_spending': category_spending,
        'recent_expenses': recent_expenses,
        'upcoming_classes': upcoming_classes[:3],
        'recent_clinical_logs': recent_clinical_logs,
        'pending_task_count': task_counts['pending'],
        'overdue_task_count': task_counts['overdue'],
        'upcoming_tasks': upcoming_tasks,
        'dashboard_notifications': user_notifications.order_by('-created_at')[:5],
        'unread_notification_count': user_notifications.filter(is_read=False).count(),
    })


@login_required
def manage_users(request):
    require_staff(request)
    users = managed_users_for(request.user)
    search_query = request.GET.get('q', '').strip()
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query)
            | Q(first_name__icontains=search_query)
            | Q(last_name__icontains=search_query)
            | Q(email__icontains=search_query)
        )
    page_obj = Paginator(users.order_by('-is_staff', 'username', 'pk'), 25).get_page(
        request.GET.get('page'),
    )
    return render(request, 'dashboard/admin.html', {
        'manage_users': True,
        'managed_users': page_obj.object_list,
        'page_obj': page_obj,
        'search_query': search_query,
    })


@login_required
def edit_user(request, user_id):
    require_staff(request)
    account = get_object_or_404(managed_users_for(request.user), pk=user_id)
    form = ManagedUserForm(
        request.POST if request.method == 'POST' else None,
        instance=account,
        actor=request.user,
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'The user account has been updated.')
        return redirect('dashboard:manage_users')

    return render(request, 'dashboard/admin.html', {
        'manage_users': True,
        'editing_account': account,
        'account_form': form,
    })


@login_required
@require_POST
def delete_user(request, user_id):
    require_staff(request)
    account = get_object_or_404(managed_users_for(request.user), pk=user_id)
    if account.pk == request.user.pk:
        messages.error(request, 'You cannot delete your own account.')
        return redirect('dashboard:manage_users')

    username = account.get_username()
    account.delete()
    messages.success(
        request,
        f'{username} and their associated tasks, schedule, clinical, budget, and notification data were deleted.',
    )
    return redirect('dashboard:manage_users')
