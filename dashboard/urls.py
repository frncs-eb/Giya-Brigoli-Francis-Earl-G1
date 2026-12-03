from django.urls import path

from . import views

app_name = 'dashboard'

urlpatterns = [
    path('dashboard/', views.home, name='home'),
<<<<<<< HEAD
    path('', views.home, name='root'),
=======
>>>>>>> origin/develop
    path('manage-users/', views.manage_users, name='manage_users'),
    path('manage-users/<int:user_id>/edit/', views.edit_user, name='edit_user'),
]
