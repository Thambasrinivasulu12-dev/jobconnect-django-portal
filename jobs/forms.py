"""
Forms for job search, job applications, and admin job/application management.
"""
from django import forms
from django.utils import timezone

from accounts.forms import BootstrapFormMixin
from .models import Application, Job


class JobSearchForm(BootstrapFormMixin, forms.Form):
    """Filter form for searching jobs by keyword, skills, location, and company."""

    q = forms.CharField(
        required=False,
        label='Keyword',
        widget=forms.TextInput(
            attrs={'placeholder': 'Job title, keyword, or skill...'}
        ),
    )
    skills = forms.CharField(
        required=False,
        label='Skills',
        widget=forms.TextInput(
            attrs={'placeholder': 'e.g., Python, Django, SQL'}
        ),
    )
    location = forms.CharField(
        required=False,
        label='Location',
        widget=forms.TextInput(
            attrs={'placeholder': 'e.g., Bengaluru, Remote'}
        ),
    )
    company = forms.CharField(
        required=False,
        label='Company',
        widget=forms.TextInput(
            attrs={'placeholder': 'e.g., TechNova'}
        ),
    )
    job_type = forms.ChoiceField(
        required=False,
        label='Job Type',
        choices=[('', 'All Job Types')] + Job.JOB_TYPE_CHOICES,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap_classes()


class JobForm(BootstrapFormMixin, forms.ModelForm):
    """Form used in the Admin Dashboard to create or edit job listings."""

    class Meta:
        model = Job
        fields = (
            'title',
            'company',
            'location',
            'job_type',
            'experience_level',
            'salary_range',
            'skills_required',
            'deadline',
            'description',
            'responsibilities',
            'is_active',
        )
        widgets = {
            'title': forms.TextInput(
                attrs={'placeholder': 'e.g., Junior Python Django Developer'}
            ),
            'company': forms.TextInput(
                attrs={'placeholder': 'e.g., CloudPeak Technologies'}
            ),
            'location': forms.TextInput(
                attrs={'placeholder': 'e.g., Bengaluru / Remote'}
            ),
            'salary_range': forms.TextInput(
                attrs={'placeholder': 'e.g., 4.5 LPA - 7 LPA'}
            ),
            'skills_required': forms.TextInput(
                attrs={'placeholder': 'Python, Django, HTML, CSS, SQL'}
            ),
            'deadline': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(
                attrs={
                    'rows': 5,
                    'placeholder': 'Describe the role, team, and ideal candidate...',
                }
            ),
            'responsibilities': forms.Textarea(
                attrs={
                    'rows': 4,
                    'placeholder': 'List key responsibilities (one per line)...',
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap_classes()

    def clean_skills_required(self):
        skills = self.cleaned_data.get('skills_required', '').strip()
        cleaned_list = [s.strip() for s in skills.split(',') if s.strip()]
        if not cleaned_list:
            raise forms.ValidationError(
                'Please enter at least one required skill.'
            )
        return ', '.join(cleaned_list)

    def clean_deadline(self):
        deadline = self.cleaned_data.get('deadline')
        if deadline and not self.instance.pk and deadline < timezone.localdate():
            raise forms.ValidationError(
                'Application deadline cannot be in the past.'
            )
        return deadline


class JobApplicationForm(BootstrapFormMixin, forms.ModelForm):
    """Form for candidates to apply to a job with cover letter and resume."""

    use_profile_resume = forms.BooleanField(
        required=False,
        initial=True,
        label='Use the resume saved in my profile',
    )

    class Meta:
        model = Application
        fields = ('cover_letter', 'resume')
        widgets = {
            'cover_letter': forms.Textarea(
                attrs={
                    'rows': 5,
                    'placeholder': (
                        'Write a short note highlighting your relevant skills, '
                        'projects, and interest in this role...'
                    ),
                }
            ),
            'resume': forms.FileInput(attrs={'accept': '.pdf,.doc,.docx'}),
        }

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
        self.apply_bootstrap_classes()

        profile = getattr(user, 'profile', None) if user else None
        self.has_profile_resume = bool(profile and profile.resume)
        if not self.has_profile_resume:
            self.fields['use_profile_resume'].initial = False
            self.fields['use_profile_resume'].widget = forms.HiddenInput()

    def clean(self):
        cleaned_data = super().clean()
        uploaded_resume = cleaned_data.get('resume')
        use_profile = cleaned_data.get('use_profile_resume')

        if not uploaded_resume and not (use_profile and self.has_profile_resume):
            raise forms.ValidationError(
                'Please upload a resume (PDF, DOC, or DOCX) or save one in your profile before applying.'
            )
        return cleaned_data


class ApplicationStatusForm(BootstrapFormMixin, forms.ModelForm):
    """Form used by admins to update application status and leave candidate notes."""

    class Meta:
        model = Application
        fields = ('status', 'admin_notes')
        widgets = {
            'admin_notes': forms.Textarea(
                attrs={
                    'rows': 3,
                    'placeholder': 'Optional feedback or interview schedule details...',
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap_classes()
