import logging
from datetime import datetime, time, timedelta
from decimal import Decimal
from django.apps import apps
from django.db.models import Sum
from django.utils import timezone
from .models import Notification, NotificationPreference

logger=logging.getLogger(__name__)

def generate_for_user(user, now=None):
    now=timezone.localtime(now or timezone.now()); today=now.date(); prefs,_=NotificationPreference.objects.get_or_create(user=user); made=0; data_present=False
    def add(category,level,title,message,key,link='',deadline_at=None):
        nonlocal made
        if not getattr(prefs,category.lower(),True): return
        notification,created=Notification.objects.get_or_create(
            user=user,
            dedupe_key=key,
            defaults={'category':category,'level':level,'title':title[:120],'message':message[:255],'link':link[:200],'deadline_at':deadline_at},
        )
        if not created:
            updates=[]
            for field,value in (('category',category),('level',level),('title',title[:120]),('message',message[:255]),('link',link[:200]),('deadline_at',deadline_at)):
                if getattr(notification,field)!=value:
                    setattr(notification,field,value)
                    updates.append(field)
            if updates:
                notification.save(update_fields=updates)
        made+=int(created)
    if apps.is_installed('budget'):
      try:
        from budget.models import BudgetAllowance
        allowances=BudgetAllowance.objects.filter(user=user); active=allowances.filter(start_date__lte=today,end_date__gte=today).annotate(spent=Sum('expenses__amount')).order_by('-start_date')
        data_present |= allowances.exists(); allowance=active.first()
        if allowance:
          spent=allowance.spent or Decimal('0'); pct=spent*100/allowance.amount
          link=__import__('django.urls',fromlist=['reverse']).reverse('budget:home')
          if pct>=80: add('BUDGET','WARNING',"You've used 80% of your allowance",f'You have spent ₱{spent} of ₱{allowance.amount}.',f'budget:{allowance.pk}:80',link)
          if pct>100: add('BUDGET','DANGER',f'Over budget by ₱{spent-allowance.amount:.2f}',f'You have spent ₱{spent} of ₱{allowance.amount}.',f'budget:{allowance.pk}:100',link)
          if (allowance.end_date-today).days<=2: add('BUDGET','INFO','Allowance ending soon',f'Your allowance ends on {allowance.end_date}.',f'budget:{allowance.pk}:ending',link)
        expired=allowances.filter(end_date__lt=today).order_by('-end_date').first()
        if expired:
          from django.urls import reverse
          add('BUDGET','WARNING','Allowance period ended',f'Your allowance ended on {expired.end_date}. Please add a new allowance.',f'budget:{expired.pk}:expired',reverse('budget:home'))
        elif not allowance and allowances.exists() and not expired:
          from django.urls import reverse
          add('BUDGET','INFO','Set a new allowance','Your previous allowance has ended.',f'budget:none:{today:%Y-%m}',reverse('budget:home'))
      except Exception: logger.exception('Budget reminder source failed for user %s',user.pk)
    if apps.is_installed('schedule'):
      try:
        from schedule.models import ClassSchedule
        qs=ClassSchedule.objects.filter(user=user,day_of_week=today.isoweekday()); data_present |= ClassSchedule.objects.filter(user=user).exists()
        for c in qs:
          start=timezone.make_aware(datetime.combine(today,c.start_time),timezone.get_current_timezone())
          if now<=start<=now+timedelta(minutes=prefs.class_lead_minutes):
            from django.urls import reverse
            add('SCHEDULE','INFO',f'Class starting soon: {c.subject_name} at {c.start_time:%I:%M %p}, {c.room or ""}',f'{c.subject_name} starts at {c.start_time:%I:%M %p}.',f'class:{c.pk}:{today}',reverse('schedule:calendar'))
      except Exception: logger.exception('Schedule reminder source failed for user %s',user.pk)
    if apps.is_installed('tasks'):
      try:
        from tasks.models import Task
        tasks=Task.objects.filter(user=user,status__in=['NOT_STARTED','IN_PROGRESS']); data_present |= Task.objects.filter(user=user).exists()
        active_task_keys=set()
        for t in tasks:
          delta=t.due_date-now
          from django.urls import reverse
          link=reverse('tasks:home')
          if delta.total_seconds()<=0:
            key=f'task:{t.pk}:overdue'
            add('TASK','DANGER',f'Task overdue: {t.title}',f'{t.title} for {t.course} was due on {t.due_date:%b %d, %Y at %I:%M %p}. Mark it done or update its deadline.',key,link,t.due_date)
            active_task_keys.add(key)
          elif delta<=timedelta(hours=48):
            due_at=timezone.localtime(t.due_date,timezone.get_current_timezone())
            deadline_label=due_at.strftime('%b %d, %Y at %I:%M %p')
            if delta<=timedelta(hours=3):
              key=f'task:{t.pk}:urgent'
              add('TASK','DANGER',f'Due soon: {t.title}',f'{t.title} for {t.course} is due on {deadline_label}.',key,link,t.due_date)
            else:
              key=f'task:{t.pk}:soon'
              add('TASK','WARNING',f'Task due soon: {t.title}',f'{t.title} for {t.course} is due on {deadline_label}.',key,link,t.due_date)
            active_task_keys.add(key)
        stale_task_notifications=Notification.objects.filter(user=user,category='TASK',dedupe_key__startswith='task:')
        for task_notification in stale_task_notifications:
          task_id=task_notification.dedupe_key.split(':')[1]
          active_task=Task.objects.filter(user=user,pk=task_id,status__in=['NOT_STARTED','IN_PROGRESS']).first()
          is_overdue_notice=task_notification.dedupe_key == f'task:{task_id}:overdue'
          if task_notification.dedupe_key not in active_task_keys and (not active_task or active_task.due_date > now or not is_overdue_notice):
            task_notification.delete()
        for done_task in Task.objects.filter(user=user,status='DONE'):
          Notification.objects.filter(user=user,dedupe_key__startswith=f'task:{done_task.pk}:').delete()
      except Exception: logger.exception('Task reminder source failed for user %s',user.pk)
    if apps.is_installed('clinical'):
      try:
        from clinical.models import ClinicalLog
        qs=ClinicalLog.objects.filter(user=user); data_present |= qs.exists()
        if not qs.exists():
          from django.urls import reverse
          add('CLINICAL','INFO','Add a clinical case','Record a new clinical case in your clinical log.', 'clinical:add-case', reverse('clinical:home'))
        for d in qs.filter(duty_date=today):
          from django.urls import reverse
          link=reverse('clinical:home')
          add('CLINICAL','INFO',f'Duty scheduled at {d.hospital}',f'Your duty at {d.hospital} is today.',f'duty:{d.pk}:{d.duty_date}',link)
      except Exception: logger.exception('Clinical reminder source failed for user %s',user.pk)
    Notification.objects.filter(user=user,dedupe_key='system:welcome').delete()
    Notification.objects.filter(user=user,dedupe_key__contains=':update').delete()
    Notification.objects.filter(user=user,is_read=True,created_at__lt=now-timedelta(days=30)).delete()
    stale=list(Notification.objects.filter(user=user).order_by('-created_at').values_list('pk',flat=True)[100:])
    if stale: Notification.objects.filter(pk__in=stale,user=user).delete()
    return made
