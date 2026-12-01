from django import forms
from django.contrib.auth import get_user_model


class ManagedUserForm(forms.ModelForm):
    email = forms.EmailField()

    class Meta:
        model = get_user_model()
        fields = ('username', 'first_name', 'last_name', 'email', 'is_active', 'is_staff')
        widgets = {
            'is_active': forms.CheckboxInput(attrs={'class': 'account-checkbox'}),
            'is_staff': forms.CheckboxInput(attrs={'class': 'account-checkbox'}),
        }

    def __init__(self, *args, actor=None, **kwargs):
        self.actor = actor
        super().__init__(*args, **kwargs)

    def clean_email(self):
        email = self.cleaned_data['email'].strip()
        user_model = get_user_model()
        duplicate = user_model.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if duplicate.exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean(self):
        cleaned_data = super().clean()
        if self.actor and self.instance.pk == self.actor.pk:
            if not cleaned_data.get('is_active'):
                self.add_error('is_active', 'You cannot deactivate your own account.')
            if not cleaned_data.get('is_staff'):
                self.add_error('is_staff', 'You cannot remove your own admin access.')
        return cleaned_data
