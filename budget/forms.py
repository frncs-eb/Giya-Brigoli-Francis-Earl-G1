from decimal import Decimal

from django import forms
from django.db.models import Case, IntegerField, Value, When

from .models import BudgetAllowance, Expense


class BudgetAllowanceForm(forms.ModelForm):
    amount = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal('0.01'),
        error_messages={'min_value': 'The allowance amount must be greater than zero.'},
    )

    class Meta:
        model = BudgetAllowance
        fields = ('amount', 'period_type', 'start_date', 'end_date')
        widgets = {
            'start_date': forms.DateInput(attrs={
                'type': 'text',
                'class': 'budget-date-input',
                'autocomplete': 'off',
                'readonly': 'readonly',
            }),
            'end_date': forms.DateInput(attrs={
                'type': 'text',
                'class': 'budget-date-input',
                'autocomplete': 'off',
                'readonly': 'readonly',
            }),
        }

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.instance.user = user
        self.fields['period_type'].choices = [('', 'Choose period')] + [
            choice for choice in self.fields['period_type'].choices if choice[0]
        ]

    def save(self, commit=True):
        allowance = super().save(commit=False)
        allowance.user = self.user
        if commit:
            allowance.save()
            self.save_m2m()
        return allowance


class ExpenseForm(forms.ModelForm):
    amount = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal('0.01'),
        error_messages={'min_value': 'The expense amount must be greater than zero.'},
    )

    class Meta:
        model = Expense
        fields = ('allowance', 'category', 'item_name', 'amount', 'expense_date')
        widgets = {
            'expense_date': forms.DateInput(attrs={
                'type': 'text',
                'class': 'budget-date-input',
                'autocomplete': 'off',
                'readonly': 'readonly',
            }),
        }

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['allowance'].queryset = BudgetAllowance.objects.filter(
            user=user,
        ).order_by('-start_date', '-created_at')
        self.fields['allowance'].label_from_instance = self.allowance_label
        self.fields['allowance'].empty_label = 'Choose allowance'
        self.fields['category'].empty_label = 'Choose category'
        self.fields['category'].queryset = self.fields['category'].queryset.order_by(
            Case(When(name='Others', then=Value(1)), default=Value(0), output_field=IntegerField()),
            'name',
        )

    @staticmethod
    def allowance_label(allowance):
        owner_name = allowance.user.get_full_name().strip() or allowance.user.get_username()
        return f'{owner_name} - {allowance.get_period_type_display()} allowance'
