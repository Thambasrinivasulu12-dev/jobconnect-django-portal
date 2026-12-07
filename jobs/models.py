"""
Models for the jobs app: Job listings and candidate Applications.
"""
import os

from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone

from accounts.validators import validate_resume_file


class Job(models.Model):
    """Represents a job vacancy posted by an administrator."""

    JOB_TYPE_CHOICES = [
        ('full_time', 'Full-Time'),
        ('part_time', 'Part-Time'),
        ('internship', 'Internship'),
        ('remote', 'Remote'),
        ('contract', 'Contract'),
    ]

    EXPERIENCE_CHOICES = [
        ('fresher', 'Fresher / Entry Level'),
        ('mid', 'Mid Level (2-5 yrs)'),
        ('senior', 'Senior Level (5+ yrs)'),
    ]

    title = models.CharField(max_length=150)
    company = models.CharField(max_length=150)
    location = models.CharField(max_length=120)
    job_type = models.CharField(
        max_length=20,
        choices=JOB_TYPE_CHOICES,
        default='full_time',
    )
    experience_level = models.CharField(
        max_length=20,
        choices=EXPERIENCE_CHOICES,
        default='fresher',
    )
    salary_range = models.CharField(
        max_length=100,
        blank=True,
        help_text='e.g., 4 LPA - 7 LPA or Competitive',
    )
    skills_required = models.CharField(
        max_length=300,
        help_text='Comma-separated skills (e.g., Python, Django, SQL, REST API)',
    )
    description = models.TextField()
    responsibilities = models.TextField(
        blank=True,
        help_text='Optional key responsibilities (one per line)',
    )
    deadline = models.DateField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    posted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='posted_jobs',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} at {self.company}'

    def get_skills_list(self):
        """Return a clean list of required skills."""
        return [s.strip() for s in self.skills_required.split(',') if s.strip()]

    def get_responsibilities_list(self):
        """Split responsibilities text into non-empty lines for template display."""
        if not self.responsibilities:
            return []
        return [
            line.strip().lstrip('-').strip()
            for line in self.responsibilities.splitlines()
            if line.strip()
        ]

    def is_deadline_passed(self):
        """Check whether the application deadline has already passed."""
        if self.deadline:
            return self.deadline < timezone.localdate()
        return False

    def is_open_for_applications(self):
        """A job accepts applications only when active and before its deadline."""
        return self.is_active and not self.is_deadline_passed()


class Application(models.Model):
    """Represents a user's application to a specific job vacancy."""

    STATUS_CHOICES = [
        ('applied', 'Applied'),
        ('under_review', 'Under Review'),
        ('shortlisted', 'Shortlisted'),
        ('interview', 'Interview Scheduled'),
        ('hired', 'Hired / Selected'),
        ('rejected', 'Rejected'),
    ]

    STATUS_BADGE_CLASSES = {
        'applied': 'primary',
        'under_review': 'info',
        'shortlisted': 'warning',
        'interview': 'dark',
        'hired': 'success',
        'rejected': 'danger',
    }

    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='applications',
    )
    applicant = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='applications',
    )
    resume = models.FileField(
        upload_to='application_resumes/',
        blank=True,
        null=True,
        validators=[validate_resume_file],
    )
    cover_letter = models.TextField(
        blank=True,
        help_text='Explain why you are a good fit for this role',
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='applied',
    )
    admin_notes = models.TextField(
        blank=True,
        help_text='Optional feedback or interview instructions from recruiter',
    )
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('job', 'applicant')
        ordering = ['-applied_at']

    def __str__(self):
        return f'{self.applicant.username} -> {self.job.title} ({self.get_status_display()})'

    def status_badge_class(self):
        """Return Bootstrap contextual color class for the current status."""
        return self.STATUS_BADGE_CLASSES.get(self.status, 'secondary')

    def get_effective_resume(self):
        """Return the application resume, or fall back to the applicant's profile resume."""
        if self.resume:
            return self.resume
        profile = getattr(self.applicant, 'profile', None)
        if profile and profile.resume:
            return profile.resume
        return None

    def resume_filename(self):
        """Return the display filename for the effective resume."""
        resume_file = self.get_effective_resume()
        if resume_file:
            return os.path.basename(resume_file.name)
        return ''
