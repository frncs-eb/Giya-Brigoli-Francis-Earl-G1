from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(
        template_name='accounts/login.html',
        authentication_form=views.EmailAuthenticationForm,
        redirect_authenticated_user=True,
    ), name='login'),
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    path('password/change/', views.PasswordChangeViewWithMessage.as_view(
        template_name='accounts/password_change.html',
        success_url=reverse_lazy('accounts:profile'),
    ), name='password_change'),
    path('logout/', auth_views.LogoutView.as_view(
        next_page='accounts:login',
    ), name='logout'),
]
