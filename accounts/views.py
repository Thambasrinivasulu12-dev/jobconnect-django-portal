"""
Views for user authentication, profile editing, and resume management.
"""
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import (
    ProfileUpdateForm,
    ResumeUploadForm,
    UserLoginForm,
    UserRegistrationForm,
    UserUpdateForm,
)
from .models import UserProfile


def register_view(request):
    """Register a new candidate account and automatically sign them in."""
    if request.user.is_authenticated:
        return redirect('jobs:home')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request,
                f'Welcome to JobConnect, {user.first_name or user.username}! '
                'Complete your profile and upload a resume to start applying.',
            )
            return redirect('accounts:profile')
        messages.error(request, 'Please correct the errors below to create your account.')
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Authenticate an existing user securely and redirect appropriately."""
    if request.user.is_authenticated:
        return redirect('jobs:home')

    next_url = request.GET.get('next') or request.POST.get('next') or ''

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(
                request,
                f'Welcome back, {user.first_name or user.username}!',
            )
            if next_url and url_has_allowed_host_and_scheme(
                next_url, allowed_hosts={request.get_host()}
            ):
                return redirect(next_url)
            if user.is_staff:
                return redirect('jobs:admin_dashboard')
            return redirect('jobs:job_list')
        messages.error(request, 'Invalid username or password. Please try again.')
    else:
        form = UserLoginForm(request)

    return render(
        request,
        'accounts/login.html',
        {'form': form, 'next': next_url},
    )


@require_POST
def logout_view(request):
    """Log out the current user via POST to protect against CSRF logout attacks."""
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('jobs:home')


@login_required
def profile_view(request):
    """Allow authenticated users to view and update their profile and resume."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    old_resume_name = profile.resume.name if profile.resume else None

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=profile,
        )
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            updated_profile = profile_form.save()

            # Remove old resume file from storage if a new one replaced it
            if (
                'resume' in request.FILES
                and old_resume_name
                and updated_profile.resume
                and old_resume_name != updated_profile.resume.name
            ):
                updated_profile.resume.storage.delete(old_resume_name)

            messages.success(request, 'Your profile has been updated successfully.')
            return redirect('accounts:profile')
        messages.error(request, 'Please fix the errors highlighted below.')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)

    return render(
        request,
        'accounts/profile.html',
        {
            'user_form': user_form,
            'profile_form': profile_form,
            'profile': profile,
        },
    )


@login_required
def resume_manage_view(request):
    """Dedicated page for uploading, previewing, replacing, or deleting a resume."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    old_resume_name = profile.resume.name if profile.resume else None

    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            updated_profile = form.save()
            if (
                old_resume_name
                and updated_profile.resume
                and old_resume_name != updated_profile.resume.name
            ):
                updated_profile.resume.storage.delete(old_resume_name)

            messages.success(request, 'Resume uploaded and saved to your profile.')
            return redirect('accounts:resume_manage')
        messages.error(request, 'Could not upload resume. Please check the file requirements.')
    else:
        form = ResumeUploadForm(instance=profile)

    return render(
        request,
        'accounts/resume_manage.html',
        {
            'form': form,
            'profile': profile,
        },
    )


@login_required
@require_POST
def delete_resume_view(request):
    """Delete the user's currently saved profile resume."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if profile.resume:
        profile.resume.delete(save=True)
        messages.info(request, 'Your saved resume has been removed.')
    else:
        messages.warning(request, 'You do not have a saved resume to delete.')
    return redirect('accounts:resume_manage')
