from django.urls import path

from . import views

app_name = 'jobs'

urlpatterns = [
    # Public job portal
    path('', views.home_view, name='home'),
    path('jobs/', views.job_list_view, name='job_list'),
    path('jobs/<int:pk>/', views.job_detail_view, name='job_detail'),

    # Candidate application workflow
    path('jobs/<int:pk>/apply/', views.apply_job_view, name='apply_job'),
    path('my-applications/', views.my_applications_view, name='my_applications'),
    path(
        'my-applications/<int:pk>/withdraw/',
        views.withdraw_application_view,
        name='withdraw_application',
    ),

    # Custom Admin Dashboard
    path('dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('dashboard/jobs/', views.admin_job_list_view, name='admin_job_list'),
    path('dashboard/jobs/create/', views.admin_job_create_view, name='admin_job_create'),
    path('dashboard/jobs/<int:pk>/edit/', views.admin_job_edit_view, name='admin_job_edit'),
    path(
        'dashboard/jobs/<int:pk>/toggle/',
        views.admin_job_toggle_status_view,
        name='admin_job_toggle',
    ),
    path(
        'dashboard/jobs/<int:pk>/delete/',
        views.admin_job_delete_view,
        name='admin_job_delete',
    ),
    path(
        'dashboard/applications/',
        views.admin_application_list_view,
        name='admin_application_list',
    ),
    path(
        'dashboard/applications/<int:pk>/',
        views.admin_application_detail_view,
        name='admin_application_detail',
    ),
    path('dashboard/users/', views.admin_user_list_view, name='admin_user_list'),
    path(
        'dashboard/users/<int:pk>/',
        views.admin_user_detail_view,
        name='admin_user_detail',
    ),
]
