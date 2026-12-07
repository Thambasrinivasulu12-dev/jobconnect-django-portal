"""
Custom Django management command to populate sample jobs and demo accounts.

Usage:
    python manage.py seed_data
"""
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import UserProfile
from jobs.models import Application, Job


class Command(BaseCommand):
    help = 'Seed initial sample jobs, demo admin, and demo candidate accounts.'

    def handle(self, *args, **options):
        # 1. Create demo admin user
        admin_user, admin_created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@jobconnect.local',
                'first_name': 'Portal',
                'last_name': 'Admin',
                'is_staff': True,
                'is_superuser': True,
            },
        )
        if admin_created:
            admin_user.set_password('Admin@1234')
            admin_user.save()
            self.stdout.write(
                self.style.SUCCESS('Created demo admin: admin / Admin@1234')
            )

        # 2. Create demo candidate user
        candidate, cand_created = User.objects.get_or_create(
            username='rahul_dev',
            defaults={
                'email': 'rahul@example.com',
                'first_name': 'Rahul',
                'last_name': 'Sharma',
            },
        )
        if cand_created:
            candidate.set_password('Candidate@1234')
            candidate.save()
            profile, _ = UserProfile.objects.get_or_create(user=candidate)
            profile.headline = 'Python & Django Fresher Developer'
            profile.phone = '+91 9876543210'
            profile.location = 'Bengaluru'
            profile.skills = 'Python, Django, SQL, HTML, CSS, Bootstrap, Git'
            profile.education = 'B.Tech in Computer Science (2026)'
            profile.experience_years = 0
            profile.bio = (
                'Enthusiastic computer science graduate passionate about building '
                'clean web applications with Python, Django, and relational databases.'
            )
            profile.save()
            self.stdout.write(
                self.style.SUCCESS(
                    'Created demo candidate: rahul_dev / Candidate@1234'
                )
            )

        # 3. Seed realistic sample job vacancies (idempotent by title + company)
        today = timezone.localdate()
        sample_jobs = [
            {
                'title': 'Junior Python & Django Developer',
                'company': 'TechNova Solutions',
                'location': 'Bengaluru',
                'job_type': 'full_time',
                'experience_level': 'fresher',
                'salary_range': '4.5 LPA - 6.5 LPA',
                'skills_required': 'Python, Django, SQL, HTML, CSS, Bootstrap',
                'deadline': today + timedelta(days=30),
                'description': (
                    'Join TechNova Solutions as a Junior Python & Django Developer. '
                    'You will build scalable web portals, RESTful endpoints, and '
                    'database-driven internal tools alongside senior engineers.'
                ),
                'responsibilities': (
                    'Develop clean backend views, models, and forms in Django\n'
                    'Design responsive templates using HTML5, CSS3, and Bootstrap\n'
                    'Write unit tests and debug SQL queries\n'
                    'Collaborate with product and QA teams via Git'
                ),
            },
            {
                'title': 'Backend Python Intern',
                'company': 'CloudPeak Technologies',
                'location': 'Remote',
                'job_type': 'internship',
                'experience_level': 'fresher',
                'salary_range': '15,000 - 25,000 / month',
                'skills_required': 'Python, Django, Git, SQLite, REST API',
                'deadline': today + timedelta(days=20),
                'description': (
                    '6-month paid internship for fresh graduates eager to gain hands-on '
                    'experience in backend engineering and automated testing.'
                ),
                'responsibilities': (
                    'Assist in maintaining Django microservices and admin dashboards\n'
                    'Write Python scripts for data validation and reporting\n'
                    'Participate in daily stand-ups and code reviews'
                ),
            },
            {
                'title': 'Full Stack Web Developer (Django + JS)',
                'company': 'FinBridge Labs',
                'location': 'Hyderabad',
                'job_type': 'full_time',
                'experience_level': 'mid',
                'salary_range': '7 LPA - 11 LPA',
                'skills_required': 'Python, Django, JavaScript, Bootstrap, PostgreSQL',
                'deadline': today + timedelta(days=25),
                'description': (
                    'FinBridge Labs is hiring a Full Stack Developer to build customer-facing '
                    'fintech dashboards with Django and modern JavaScript.'
                ),
                'responsibilities': (
                    'Architect Django models and secure authentication flows\n'
                    'Implement interactive frontend components with JavaScript\n'
                    'Optimize database queries and ensure high test coverage'
                ),
            },
            {
                'title': 'Associate Software Engineer',
                'company': 'BrightWave Digital',
                'location': 'Pune',
                'job_type': 'full_time',
                'experience_level': 'fresher',
                'salary_range': '4 LPA - 5.5 LPA',
                'skills_required': 'Python, SQL, HTML, CSS, JavaScript',
                'deadline': today + timedelta(days=35),
                'description': (
                    'An ideal entry-level role for freshers with strong fundamentals in '
                    'Python, object-oriented programming, and web technologies.'
                ),
                'responsibilities': (
                    'Build and test new web modules under mentor guidance\n'
                    'Maintain clean documentation and follow PEP 8 standards\n'
                    'Troubleshoot user-reported bugs promptly'
                ),
            },
            {
                'title': 'Django API Developer',
                'company': 'TechNova Solutions',
                'location': 'Mumbai',
                'job_type': 'remote',
                'experience_level': 'mid',
                'salary_range': '8 LPA - 12 LPA',
                'skills_required': 'Python, Django, REST API, SQL, Docker',
                'deadline': today + timedelta(days=18),
                'description': (
                    'Work remotely on high-throughput API backends powering mobile and web '
                    'clients across enterprise SaaS products.'
                ),
                'responsibilities': (
                    'Design secure, well-documented APIs in Django\n'
                    'Manage schema migrations and performance profiling\n'
                    'Mentor junior backend developers'
                ),
            },
            {
                'title': 'Frontend & UI Developer',
                'company': 'PixelCraft Studio',
                'location': 'Delhi NCR',
                'job_type': 'part_time',
                'experience_level': 'fresher',
                'salary_range': '3.5 LPA - 5 LPA',
                'skills_required': 'HTML, CSS, Bootstrap, JavaScript, Responsive Design',
                'deadline': today + timedelta(days=22),
                'description': (
                    'Craft accessible, responsive web interfaces using Bootstrap 5, '
                    'semantic HTML, and vanilla JavaScript.'
                ),
                'responsibilities': (
                    'Convert wireframes into responsive Bootstrap templates\n'
                    'Add client-side form validation and micro-interactions\n'
                    'Ensure cross-browser compatibility'
                ),
            },
        ]

        created_count = 0
        for item in sample_jobs:
            _, created = Job.objects.get_or_create(
                title=item['title'],
                company=item['company'],
                defaults={**item, 'posted_by': admin_user},
            )
            if created:
                created_count += 1

        # Create one sample application for demo candidate if none exists
        first_job = Job.objects.first()
        if first_job and not Application.objects.filter(applicant=candidate).exists():
            Application.objects.create(
                job=first_job,
                applicant=candidate,
                cover_letter=(
                    'I have built full-stack Django applications including JobConnect '
                    'and am excited to contribute to your engineering team.'
                ),
                status='under_review',
                admin_notes='Strong Python & Django portfolio project. Reviewing resume.',
            )

        self.stdout.write(
            self.style.SUCCESS(
                f'Seed complete: {created_count} new job(s) added '
                f'({Job.objects.count()} total jobs in database).'
            )
        )
