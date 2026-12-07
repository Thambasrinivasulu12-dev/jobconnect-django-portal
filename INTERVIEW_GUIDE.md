# JobConnect – Code Explanation & Interview Guide

Use this guide to explain **JobConnect** confidently in Python/Django fresher developer interviews.

## 1. Architecture Overview (MTV Pattern)

Django follows **MTV (Model – Template – View)**:
- **Models (`accounts/models.py`, `jobs/models.py`)**: Define SQLite database tables using Django ORM (`UserProfile`, `Job`, `Application`).
- **Views (`accounts/views.py`, `jobs/views.py`)**: Handle HTTP requests, validate permissions/forms, query the database, and return rendered HTML or redirects.
- **Templates (`templates/...`)**: Render dynamic HTML using Django Template Language (DTL) + Bootstrap 5.

## 2. Folder & File Breakdown

- `manage.py`: Entry point for Django CLI commands (`runserver`, `migrate`, `test`, `seed_data`).
- `jobconnect_project/settings.py`: Central configuration (SQLite database, `INSTALLED_APPS`, `TEMPLATES`, `STATICFILES_DIRS`, `MEDIA_ROOT`, login redirects, Bootstrap alert tag mapping).
- `jobconnect_project/urls.py`: Root URL router connecting `/accounts/`, `/`, `/admin/`, and development media file serving.
- `accounts/validators.py`: Custom validators for resume file extensions (`.pdf`, `.doc`, `.docx`), 5 MB size limit, and phone number format.
- `accounts/signals.py`: Uses `@receiver(post_save, sender=User)` so every new user automatically gets a `UserProfile` row.
- `accounts/forms.py`: `UserRegistrationForm`, `UserLoginForm`, `UserUpdateForm`, `ProfileUpdateForm`, `ResumeUploadForm` with Bootstrap styling via `BootstrapFormMixin`.
- `jobs/models.py`: `Job` and `Application` models with foreign keys, status choices, and `unique_together = ('job', 'applicant')` to prevent duplicate applications.
- `jobs/decorators.py`: `@admin_required` decorator restricting dashboard routes to `is_staff` / `is_superuser` users and returning HTTP `403` for non-admins.
- `jobs/management/commands/seed_data.py`: Custom `manage.py seed_data` command for idempotent sample data creation.

## 3. Common Interview Questions & Answers

**Q1. How did you handle user authentication and security?**
> I used Django's built-in `django.contrib.auth` framework (`UserCreationForm`, `AuthenticationForm`, `login()`, `logout()`), which hashes passwords with PBKDF2-SHA256, enables CSRF protection on all forms, validates redirect targets with `url_has_allowed_host_and_scheme` to prevent open-redirect attacks, and enforces POST-only logout (`@require_POST`).

**Q2. How does the `UserProfile` relate to Django's `User` model?**
> `UserProfile` has a `OneToOneField` to `User` (`on_delete=models.CASCADE`), and a `post_save` signal in `accounts/signals.py` automatically creates a profile whenever a new user registers.

**Q3. How did you prevent users from applying to the same job twice?**
> At two layers: first in `apply_job_view` by checking `Application.objects.filter(job=job, applicant=request.user).exists()`, and second at the database schema level using `unique_together = ('job', 'applicant')` in `Application.Meta`.

**Q4. How does job search and multi-filtering work?**
> In `job_list_view`, I use Django ORM `Q` objects and case-insensitive `__icontains` lookups to filter `Job.objects.filter(is_active=True)` across keyword (`q`), comma-separated `skills`, `location`, `company`, and `job_type`, combined with `Paginator` for pagination.

**Q5. How did you validate resume uploads?**
> Both client-side and server-side: `static/js/main.js` checks the extension and 5 MB limit immediately in the browser for fast UX, while `accounts/validators.py` enforces `.pdf/.doc/.docx` and `<= 5 MB` on the server so invalid files can never bypass validation.
