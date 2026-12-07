"""
Forms for user registration, login, profile management, and resume uploads.
"""
from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import UserProfile


class BootstrapFormMixin:
    """Applies Bootstrap 5 CSS classes to all fields in a form."""

    def apply_bootstrap_classes(self):
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault('class', 'form-check-input')
            elif isinstance(widget, forms.Select):
                widget.attrs.setdefault('class', 'form-select')
            else:
                existing = widget.attrs.get('class', '')
                widget.attrs['class'] = f'form-control {existing}'.strip()


class UserRegistrationForm(BootstrapFormMixin, UserCreationForm):
    """Handles new user registration with unique email validation."""

    first_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Enter first name'}),
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Enter last name'}),
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'placeholder': 'you@example.com'}),
    )

    class Meta:
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
            'password1',
            'password2',
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs['placeholder'] = 'Choose a username'
        self.fields['password1'].widget.attrs['placeholder'] = 'Create a strong password'
        self.fields['password2'].widget.attrs['placeholder'] = 'Confirm your password'
        self.apply_bootstrap_classes()

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'An account with this email address already exists.'
            )
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name'].strip()
        user.last_name = self.cleaned_data['last_name'].strip()
        user.email = self.cleaned_data['email'].strip().lower()
        if commit:
            user.save()
        return user


class UserLoginForm(BootstrapFormMixin, AuthenticationForm):
    """Styled login form using Django's built-in AuthenticationForm."""

    username = forms.CharField(
        widget=forms.TextInput(
            attrs={'placeholder': 'Enter your username', 'autofocus': True}
        )
    )
    password = forms.CharField(
        strip=False,
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter your password'}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap_classes()


class UserUpdateForm(BootstrapFormMixin, forms.ModelForm):
    """Updates basic User account fields (first name, last name, email)."""

    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap_classes()

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        qs = User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError(
                'Another user is already registered with this email address.'
            )
        return email


class ProfileUpdateForm(BootstrapFormMixin, forms.ModelForm):
    """Updates candidate profile details and optional resume upload."""

    class Meta:
        model = UserProfile
        fields = (
            'headline',
            'phone',
            'location',
            'experience_years',
            'education',
            'skills',
            'bio',
            'resume',
        )
        widgets = {
            'headline': forms.TextInput(
                attrs={'placeholder': 'e.g., Junior Python & Django Developer'}
            ),
            'phone': forms.TextInput(
                attrs={'placeholder': 'e.g., +91 9876543210'}
            ),
            'location': forms.TextInput(
                attrs={'placeholder': 'e.g., Bengaluru, India'}
            ),
            'experience_years': forms.NumberInput(
                attrs={'min': 0, 'max': 50}
            ),
            'education': forms.TextInput(
                attrs={'placeholder': 'e.g., B.Tech Computer Science, 2026'}
            ),
            'skills': forms.TextInput(
                attrs={'placeholder': 'Python, Django, SQL, HTML, CSS, Bootstrap'}
            ),
            'bio': forms.Textarea(
                attrs={
                    'rows': 4,
                    'placeholder': 'Summarize your skills, projects, and career goals...',
                }
            ),
            'resume': forms.FileInput(
                attrs={'accept': '.pdf,.doc,.docx'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap_classes()


class ResumeUploadForm(BootstrapFormMixin, forms.ModelForm):
    """Dedicated form for uploading or replacing a user's resume."""

    class Meta:
        model = UserProfile
        fields = ('resume',)
        widgets = {
            'resume': forms.FileInput(
                attrs={'accept': '.pdf,.doc,.docx', 'required': True}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['resume'].required = True
        self.apply_bootstrap_classes()
