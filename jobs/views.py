"""
Views for JobConnect:
- Public job portal (home, search & filter, job detail)
- Candidate workflow (apply, track applications, withdraw)
- Admin dashboard (manage jobs, view users, review & update applications)
"""
import os

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import UserProfile
from .decorators import admin_required
from .forms import (
    ApplicationStatusForm,
    JobApplicationForm,
    JobForm,
    JobSearchForm,
)
from .models import Application, Job


# ---------------------------------------------------------------------------
# Public Job Portal Views
# ---------------------------------------------------------------------------

def home_view(request):
    """Landing page with hero search, live platform stats, and latest jobs."""
    active_jobs = Job.objects.filter(is_active=True)
    featured_jobs = active_jobs[:6]

    stats = {
        'active_jobs': active_jobs.count(),
        'companies_count': active_jobs.values('company').distinct().count(),
        'candidates_count': User.objects.filter(is_staff=False).count(),
        'applications_count': Application.objects.count(),
    }

    # Collect quick-filter skill and location chips from active jobs
    popular_locations = (
        active_jobs.values_list('location', flat=True)
        .distinct()
        .order_by('location')[:6]
    )

    applied_job_ids = set()
    if request.user.is_authenticated:
        applied_job_ids = set(
            Application.objects.filter(applicant=request.user).values_list(
                'job_id', flat=True
            )
        )

    search_form = JobSearchForm()
    return render(
        request,
        'jobs/home.html',
        {
            'featured_jobs': featured_jobs,
            'stats': stats,
            'popular_locations': popular_locations,
            'applied_job_ids': applied_job_ids,
            'search_form': search_form,
        },
    )


def job_list_view(request):
    """Display active job vacancies with multi-criteria search and filtering."""
    jobs_qs = Job.objects.filter(is_active=True).select_related('posted_by')
    form = JobSearchForm(request.GET or None)

    if form.is_valid():
        q = form.cleaned_data.get('q', '').strip()
        skills = form.cleaned_data.get('skills', '').strip()
        location = form.cleaned_data.get('location', '').strip()
        company = form.cleaned_data.get('company', '').strip()
        job_type = form.cleaned_data.get('job_type', '').strip()

        if q:
            jobs_qs = jobs_qs.filter(
                Q(title__icontains=q)
                | Q(skills_required__icontains=q)
                | Q(company__icontains=q)
                | Q(location__icontains=q)
                | Q(description__icontains=q)
            )

        if skills:
            skill_terms = [s.strip() for s in skills.split(',') if s.strip()]
            for term in skill_terms:
                jobs_qs = jobs_qs.filter(
                    Q(skills_required__icontains=term) | Q(title__icontains=term)
                )

        if location:
            jobs_qs = jobs_qs.filter(location__icontains=location)

        if company:
            jobs_qs = jobs_qs.filter(company__icontains=company)

        if job_type:
            jobs_qs = jobs_qs.filter(job_type=job_type)

    total_results = jobs_qs.count()
    paginator = Paginator(jobs_qs, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    applied_job_ids = set()
    if request.user.is_authenticated:
        applied_job_ids = set(
            Application.objects.filter(applicant=request.user).values_list(
                'job_id', flat=True
            )
        )

    # Build query string without 'page' for pagination links
    query_params = request.GET.copy()
    query_params.pop('page', None)

    return render(
        request,
        'jobs/job_list.html',
        {
            'form': form,
            'page_obj': page_obj,
            'total_results': total_results,
            'applied_job_ids': applied_job_ids,
            'query_string': query_params.urlencode(),
        },
    )


def job_detail_view(request, pk):
    """Display complete job details, application status, and related roles."""
    job = get_object_or_404(Job, pk=pk)
    if not job.is_active and not (
        request.user.is_authenticated and request.user.is_staff
    ):
        raise Http404('This job listing is no longer active.')

    existing_application = None
    if request.user.is_authenticated:
        existing_application = Application.objects.filter(
            job=job, applicant=request.user
        ).first()

    related_jobs = (
        Job.objects.filter(is_active=True)
        .exclude(pk=job.pk)
        .filter(Q(company__iexact=job.company) | Q(location__iexact=job.location))[:3]
    )

    return render(
        request,
        'jobs/job_detail.html',
        {
            'job': job,
            'existing_application': existing_application,
            'related_jobs': related_jobs,
        },
    )


# ---------------------------------------------------------------------------
# Candidate Application & Status Tracking Views
# ---------------------------------------------------------------------------

@login_required
def apply_job_view(request, pk):
    """Allow an authenticated candidate to apply for an open job."""
    job = get_object_or_404(Job, pk=pk, is_active=True)

    if not job.is_open_for_applications():
        messages.warning(
            request,
            'The application deadline for this job has passed.',
        )
        return redirect('jobs:job_detail', pk=job.pk)

    existing_application = Application.objects.filter(
        job=job, applicant=request.user
    ).first()
    if existing_application:
        messages.info(
            request,
            f'You have already applied for "{job.title}". '
            f'Current status: {existing_application.get_status_display()}.',
        )
        return redirect('jobs:my_applications')

    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = JobApplicationForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.applicant = request.user

            uploaded_resume = form.cleaned_data.get('resume')
            use_profile_resume = form.cleaned_data.get('use_profile_resume')

            if not uploaded_resume and use_profile_resume and profile.resume:
                # Copy the profile resume so the application retains a snapshot
                filename = os.path.basename(profile.resume.name)
                with profile.resume.open('rb') as f:
                    application.resume.save(
                        filename,
                        ContentFile(f.read()),
                        save=False,
                    )

            application.save()
            messages.success(
                request,
                f'Your application for "{job.title}" at {job.company} has been submitted!',
            )
            return redirect('jobs:my_applications')
        messages.error(request, 'Please correct the errors below before submitting.')
    else:
        form = JobApplicationForm(user=request.user)

    return render(
        request,
        'jobs/apply_job.html',
        {
            'job': job,
            'form': form,
            'profile': profile,
        },
    )


@login_required
def my_applications_view(request):
    """Candidate application status tracker with summary counts and status filter."""
    all_apps = Application.objects.filter(applicant=request.user).select_related('job')
    selected_status = request.GET.get('status', '').strip()

    valid_statuses = dict(Application.STATUS_CHOICES)
    if selected_status and selected_status in valid_statuses:
        applications = all_apps.filter(status=selected_status)
    else:
        selected_status = ''
        applications = all_apps

    status_counts = {
        'total': all_apps.count(),
        'applied': all_apps.filter(status='applied').count(),
        'under_review': all_apps.filter(status='under_review').count(),
        'shortlisted': all_apps.filter(status='shortlisted').count(),
        'interview': all_apps.filter(status='interview').count(),
        'hired': all_apps.filter(status='hired').count(),
        'rejected': all_apps.filter(status='rejected').count(),
    }

    return render(
        request,
        'jobs/my_applications.html',
        {
            'applications': applications,
            'status_counts': status_counts,
            'selected_status': selected_status,
            'status_choices': Application.STATUS_CHOICES,
        },
    )


@login_required
@require_POST
def withdraw_application_view(request, pk):
    """Allow candidate to withdraw an application before final decision."""
    application = get_object_or_404(
        Application, pk=pk, applicant=request.user
    )
    if application.status not in ('applied', 'under_review'):
        messages.warning(
            request,
            'Applications that are already shortlisted, interviewed, or finalized cannot be withdrawn.',
        )
        return redirect('jobs:my_applications')

    job_title = application.job.title
    if application.resume:
        application.resume.delete(save=False)
    application.delete()
    messages.info(request, f'Your application for "{job_title}" has been withdrawn.')
    return redirect('jobs:my_applications')


# ---------------------------------------------------------------------------
# Admin Dashboard Views
# ---------------------------------------------------------------------------

@admin_required
def admin_dashboard_view(request):
    """Main Admin Dashboard showing KPIs, recent jobs, and recent applications."""
    stats = {
        'total_jobs': Job.objects.count(),
        'active_jobs': Job.objects.filter(is_active=True).count(),
        'total_users': User.objects.filter(is_staff=False).count(),
        'total_applications': Application.objects.count(),
        'pending_applications': Application.objects.filter(
            status__in=['applied', 'under_review']
        ).count(),
        'shortlisted_applications': Application.objects.filter(
            status__in=['shortlisted', 'interview', 'hired']
        ).count(),
    }

    recent_jobs = Job.objects.annotate(
        app_count=Count('applications')
    ).order_by('-created_at')[:5]

    recent_applications = (
        Application.objects.select_related('job', 'applicant')
        .order_by('-applied_at')[:6]
    )

    return render(
        request,
        'jobs/admin_panel/dashboard.html',
        {
            'stats': stats,
            'recent_jobs': recent_jobs,
            'recent_applications': recent_applications,
        },
    )


@admin_required
def admin_job_list_view(request):
    """Admin view to list, search, toggle, edit, and delete all job postings."""
    jobs_qs = Job.objects.annotate(app_count=Count('applications')).order_by('-created_at')
    q = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()

    if q:
        jobs_qs = jobs_qs.filter(
            Q(title__icontains=q)
            | Q(company__icontains=q)
            | Q(location__icontains=q)
        )
    if status_filter == 'active':
        jobs_qs = jobs_qs.filter(is_active=True)
    elif status_filter == 'inactive':
        jobs_qs = jobs_qs.filter(is_active=False)

    return render(
        request,
        'jobs/admin_panel/job_list.html',
        {
            'jobs': jobs_qs,
            'q': q,
            'status_filter': status_filter,
        },
    )


@admin_required
def admin_job_create_view(request):
    """Create a new job posting from the Admin Dashboard."""
    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.posted_by = request.user
            job.save()
            messages.success(request, f'Job "{job.title}" has been published.')
            return redirect('jobs:admin_job_list')
        messages.error(request, 'Please fix the validation errors below.')
    else:
        form = JobForm()

    return render(
        request,
        'jobs/admin_panel/job_form.html',
        {'form': form, 'page_title': 'Post New Job', 'is_edit': False},
    )


@admin_required
def admin_job_edit_view(request, pk):
    """Edit an existing job posting from the Admin Dashboard."""
    job = get_object_or_404(Job, pk=pk)

    if request.method == 'POST':
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            updated_job = form.save()
            messages.success(
                request, f'Job "{updated_job.title}" has been updated.'
            )
            return redirect('jobs:admin_job_list')
        messages.error(request, 'Please fix the validation errors below.')
    else:
        form = JobForm(instance=job)

    return render(
        request,
        'jobs/admin_panel/job_form.html',
        {
            'form': form,
            'job': job,
            'page_title': f'Edit Job: {job.title}',
            'is_edit': True,
        },
    )


@admin_required
@require_POST
def admin_job_toggle_status_view(request, pk):
    """Toggle a job's active/inactive visibility."""
    job = get_object_or_404(Job, pk=pk)
    job.is_active = not job.is_active
    job.save(update_fields=['is_active', 'updated_at'])
    state = 'activated' if job.is_active else 'deactivated'
    messages.info(request, f'Job "{job.title}" has been {state}.')
    return redirect('jobs:admin_job_list')


@admin_required
def admin_job_delete_view(request, pk):
    """Confirm and delete a job posting."""
    job = get_object_or_404(Job, pk=pk)
    if request.method == 'POST':
        title = job.title
        job.delete()
        messages.success(request, f'Job "{title}" has been deleted.')
        return redirect('jobs:admin_job_list')

    return render(
        request,
        'jobs/admin_panel/job_confirm_delete.html',
        {'job': job},
    )


@admin_required
def admin_application_list_view(request):
    """View and filter all candidate applications across all jobs."""
    apps_qs = Application.objects.select_related(
        'job', 'applicant', 'applicant__profile'
    ).order_by('-applied_at')

    job_id = request.GET.get('job', '').strip()
    status_filter = request.GET.get('status', '').strip()
    q = request.GET.get('q', '').strip()

    if job_id.isdigit():
        apps_qs = apps_qs.filter(job_id=int(job_id))
    if status_filter and status_filter in dict(Application.STATUS_CHOICES):
        apps_qs = apps_qs.filter(status=status_filter)
    if q:
        apps_qs = apps_qs.filter(
            Q(applicant__username__icontains=q)
            | Q(applicant__first_name__icontains=q)
            | Q(applicant__last_name__icontains=q)
            | Q(applicant__email__icontains=q)
            | Q(job__title__icontains=q)
            | Q(job__company__icontains=q)
        )

    jobs_for_filter = Job.objects.order_by('title')

    return render(
        request,
        'jobs/admin_panel/application_list.html',
        {
            'applications': apps_qs,
            'jobs_for_filter': jobs_for_filter,
            'status_choices': Application.STATUS_CHOICES,
            'selected_job': job_id,
            'selected_status': status_filter,
            'q': q,
        },
    )


@admin_required
def admin_application_detail_view(request, pk):
    """Review a single application and update its status or recruiter notes."""
    application = get_object_or_404(
        Application.objects.select_related('job', 'applicant', 'applicant__profile'),
        pk=pk,
    )

    if request.method == 'POST':
        form = ApplicationStatusForm(request.POST, instance=application)
        if form.is_valid():
            updated = form.save()
            messages.success(
                request,
                f'Application status updated to "{updated.get_status_display()}".',
            )
            return redirect('jobs:admin_application_detail', pk=application.pk)
        messages.error(request, 'Could not update application status.')
    else:
        form = ApplicationStatusForm(instance=application)

    return render(
        request,
        'jobs/admin_panel/application_detail.html',
        {
            'application': application,
            'form': form,
        },
    )


@admin_required
def admin_user_list_view(request):
    """List all registered users with their profile info and application counts."""
    users_qs = (
        User.objects.select_related('profile')
        .annotate(app_count=Count('applications'))
        .order_by('-date_joined')
    )
    q = request.GET.get('q', '').strip()
    role = request.GET.get('role', '').strip()

    if q:
        users_qs = users_qs.filter(
            Q(username__icontains=q)
            | Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(email__icontains=q)
            | Q(profile__skills__icontains=q)
            | Q(profile__location__icontains=q)
        )
    if role == 'candidates':
        users_qs = users_qs.filter(is_staff=False)
    elif role == 'admins':
        users_qs = users_qs.filter(is_staff=True)

    return render(
        request,
        'jobs/admin_panel/user_list.html',
        {
            'users_list': users_qs,
            'q': q,
            'role': role,
        },
    )


@admin_required
def admin_user_detail_view(request, pk):
    """Inspect a registered user's profile, resume, and application history."""
    target_user = get_object_or_404(
        User.objects.select_related('profile'), pk=pk
    )
    user_applications = (
        Application.objects.filter(applicant=target_user)
        .select_related('job')
        .order_by('-applied_at')
    )

    return render(
        request,
        'jobs/admin_panel/user_detail.html',
        {
            'target_user': target_user,
            'user_applications': user_applications,
        },
    )
