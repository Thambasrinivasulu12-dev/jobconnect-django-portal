"""
Models for the accounts app.

UserProfile extends Django's built-in User model with candidate details
and resume storage using a OneToOneField relationship.
"""
import os

from django.contrib.auth.models import User
from django.db import models

from .validators import validate_phone_number, validate_resume_file


class UserProfile(models.Model):
    """Stores candidate profile information and uploaded resume."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        validators=[validate_phone_number],
        help_text='Contact phone number (e.g., +91 9876543210)',
    )
    location = models.CharField(
        max_length=120,
        blank=True,
        help_text='Current city or preferred work location',
    )
    headline = models.CharField(
        max_length=160,
        blank=True,
        help_text='Short professional title (e.g., Python & Django Developer)',
    )
    skills = models.CharField(
        max_length=300,
        blank=True,
        help_text='Comma-separated skills (e.g., Python, Django, SQL, Bootstrap)',
    )
    experience_years = models.PositiveSmallIntegerField(
        default=0,
        help_text='Total years of professional experience (0 for freshers)',
    )
    education = models.CharField(
        max_length=200,
        blank=True,
        help_text='Highest qualification (e.g., B.Tech in Computer Science)',
    )
    bio = models.TextField(
        blank=True,
        help_text='Brief summary about your background and career goals',
    )
    resume = models.FileField(
        upload_to='resumes/',
        blank=True,
        null=True,
        validators=[validate_resume_file],
        help_text='Accepted formats: PDF, DOC, DOCX (max 5 MB)',
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

    def get_skills_list(self):
        """Return a clean list of stripped skill tags."""
        if not self.skills:
            return []
        return [skill.strip() for skill in self.skills.split(',') if skill.strip()]

    def resume_filename(self):
        """Return only the file name without the directory prefix."""
        if self.resume:
            return os.path.basename(self.resume.name)
        return ''

    def completion_percentage(self):
        """Calculate profile completion score out of 100 for dashboard UX."""
        checks = [
            bool(self.user.first_name and self.user.last_name),
            bool(self.user.email),
            bool(self.phone),
            bool(self.location),
            bool(self.headline),
            bool(self.skills),
            bool(self.education),
            bool(self.bio),
            bool(self.resume),
        ]
        completed = sum(1 for item in checks if item)
        return round((completed / len(checks)) * 100)
