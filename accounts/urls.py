from django.urls import path

from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('resume/', views.resume_manage_view, name='resume_manage'),
    path('resume/delete/', views.delete_resume_view, name='delete_resume'),
]
