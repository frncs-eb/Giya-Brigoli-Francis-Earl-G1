from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ClinicalLogForm
from .models import ClinicalLog
from .suggestions import CASES_BY_AREA


@login_required
def home(request):
    form = ClinicalLogForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        log = form.save(commit=False)
        log.user = request.user
        log.save()
        messages.success(request, 'Clinical case logged.')
        return redirect('clinical:home')
    logs = ClinicalLog.objects.filter(user=request.user)
    return render(request, 'clinical/home.html', {
        'form': form,
        'logs': logs,
        'cases_by_area': CASES_BY_AREA,
        'show_form': request.GET.get('add') == '1' or (request.method == 'POST' and not form.is_valid()),
        'is_edit': False,
    })


@login_required
def edit(request, pk):
    log = get_object_or_404(ClinicalLog, pk=pk, user=request.user)
    if request.method == 'POST' and request.POST.get('action') == 'delete':
        log.delete()
        messages.success(request, 'Clinical case deleted.')
        return redirect('clinical:home')
    form = ClinicalLogForm(request.POST or None, instance=log)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Clinical case updated.')
        return redirect('clinical:home')
    return render(request, 'clinical/home.html', {
        'form': form,
        'cases_by_area': CASES_BY_AREA,
        'show_form': True,
        'is_edit': True,
    })
