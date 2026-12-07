# JobConnect – Online Job Portal

A complete, responsive Online Job Portal web application built with **Python**, **Django**, **Bootstrap 5**, **JavaScript**, and **SQLite**.

## Features

1. **User Registration & Authentication**: Secure signup, login, and CSRF-protected POST logout using Django's built-in PBKDF2 password hashing and session framework.
2. **Candidate Profile Management**: Edit personal details, headline, skills, education, and experience with live profile completion progress.
3. **Resume Upload & Management**: Upload, download, replace, and delete resumes (`.pdf`, `.doc`, `.docx`, max 5 MB) with both client-side and server-side validation.
4. **Job Listings & Multi-Filter Search**: Browse open vacancies and filter by keyword, comma-separated skills, location, company, and job type with pagination.
5. **Job Applications & Duplicate Prevention**: Apply using your saved profile resume or upload a tailored resume per application. Database-level `unique_together` prevents duplicate applications.
6. **Application Status Tracking**: Track live progress (`Applied`, `Under Review`, `Shortlisted`, `Interview Scheduled`, `Hired / Selected`, `Rejected`), view recruiter notes, and withdraw pending applications.
7. **Admin Dashboard**: Staff-only console to add, edit, toggle, and delete job postings, inspect registered users, and review/update candidate applications.

## Demo Accounts (Seeded via `seed_data`)

- **Admin Account**: `admin` / `Admin@1234`
- **Candidate Account**: `rahul_dev` / `Candidate@1234`

## Running Locally in VS Code

1. Open the `jobconnect` folder in VS Code (`File -> Open Folder...`).
2. Open the VS Code integrated terminal (`Ctrl + ~`) and activate the virtual environment:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
   *(If PowerShell blocks script execution, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first, or use `.\.venv\Scripts\python.exe` directly.)*
3. (Optional if setting up fresh) Install dependencies and initialize database:
   ```powershell
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py seed_data
   ```
4. Run the automated test suite:
   ```powershell
   python manage.py test
   ```
5. Start the development server:
   ```powershell
   python manage.py runserver
   ```
6. Open your browser to `http://127.0.0.1:8000/`.
   - Candidate portal: `http://127.0.0.1:8000/`
   - Custom Admin Dashboard: `http://127.0.0.1:8000/dashboard/`
   - Django Built-in Admin: `http://127.0.0.1:8000/admin/`
