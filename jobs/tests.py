"""
Automated tests for the jobs app:
job listing, search/filters, job applications, status tracking, and admin dashboard.
"""
import shutil
import tempfile
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import Application, Job

TEMP_MEDIA_ROOT = tempfile.mkdtemp(prefix='jobconnect_test_media_jobs_')


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class JobsAndAdminTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.admin_user = User.objects.create_user(
            username='admin_test',
            email='admin@test.com',
            password='AdminPass@2026',
            is_staff=True,
            is_superuser=True,
        )
        self.candidate = User.objects.create_user(
            username='cand_test',
            email='cand@test.com',
            first_name='Sneha',
            last_name='Rao',
            password='CandPass@2026',
        )
        self.job_python = Job.objects.create(
            title='Python Django Developer',
            company='TechNova',
            location='Bengaluru',
            job_type='full_time',
            skills_required='Python, Django, SQL',
            description='Build Django web applications.',
            deadline=timezone.localdate() + timedelta(days=15),
            posted_by=self.admin_user,
        )
        self.job_frontend = Job.objects.create(
            title='Bootstrap UI Designer',
            company='PixelCraft',
            location='Remote',
            job_type='remote',
            skills_required='HTML, CSS, Bootstrap, JavaScript',
            description='Design responsive Bootstrap templates.',
            deadline=timezone.localdate() + timedelta(days=10),
            posted_by=self.admin_user,
        )
        self.inactive_job = Job.objects.create(
            title='Hidden Legacy Role',
            company='OldCorp',
            location='Mumbai',
            skills_required='COBOL',
            description='Inactive job listing.',
            is_active=False,
            posted_by=self.admin_user,
        )

    def test_job_list_and_filters_by_skills_location_company(self):
        # Public list shows only active jobs
        resp = self.client.get(reverse('jobs:job_list'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Python Django Developer')
        self.assertContains(resp, 'Bootstrap UI Designer')
        self.assertNotContains(resp, 'Hidden Legacy Role')

        # Filter by skills
        resp_skill = self.client.get(reverse('jobs:job_list'), {'skills': 'Django'})
        self.assertContains(resp_skill, 'Python Django Developer')
        self.assertNotContains(resp_skill, 'Bootstrap UI Designer')

        # Filter by location
        resp_loc = self.client.get(reverse('jobs:job_list'), {'location': 'Remote'})
        self.assertContains(resp_loc, 'Bootstrap UI Designer')
        self.assertNotContains(resp_loc, 'Python Django Developer')

        # Filter by company
        resp_comp = self.client.get(reverse('jobs:job_list'), {'company': 'TechNova'})
        self.assertContains(resp_comp, 'Python Django Developer')
        self.assertNotContains(resp_comp, 'Bootstrap UI Designer')

    def test_apply_job_requires_resume_and_prevents_duplicates(self):
        self.client.force_login(self.candidate)

        # Applying without any resume fails validation
        resp_no_resume = self.client.post(
            reverse('jobs:apply_job', args=[self.job_python.pk]),
            {'cover_letter': 'Excited to join!'},
        )
        self.assertEqual(resp_no_resume.status_code, 200)
        self.assertContains(resp_no_resume, 'Please upload a resume')
        self.assertEqual(Application.objects.count(), 0)

        # Save a resume on profile and apply using it
        self.candidate.profile.resume = SimpleUploadedFile(
            'sneha_cv.pdf', b'%PDF-1.4 test resume', content_type='application/pdf'
        )
        self.candidate.profile.save()

        resp_apply = self.client.post(
            reverse('jobs:apply_job', args=[self.job_python.pk]),
            {'cover_letter': 'Strong Django skills.', 'use_profile_resume': 'on'},
        )
        self.assertRedirects(resp_apply, reverse('jobs:my_applications'))
        self.assertEqual(Application.objects.count(), 1)
        app = Application.objects.first()
        self.assertEqual(app.status, 'applied')
        self.assertTrue(bool(app.resume))

        # Second attempt redirects cleanly without creating duplicate
        resp_dup = self.client.get(
            reverse('jobs:apply_job', args=[self.job_python.pk])
        )
        self.assertRedirects(resp_dup, reverse('jobs:my_applications'))
        self.assertEqual(Application.objects.count(), 1)

    def test_candidate_track_and_withdraw_application(self):
        app = Application.objects.create(
            job=self.job_python,
            applicant=self.candidate,
            cover_letter='My note',
            status='applied',
        )
        self.client.force_login(self.candidate)

        track_resp = self.client.get(reverse('jobs:my_applications'))
        self.assertEqual(track_resp.status_code, 200)
        self.assertContains(track_resp, 'Python Django Developer')

        withdraw_resp = self.client.post(
            reverse('jobs:withdraw_application', args=[app.pk])
        )
        self.assertRedirects(withdraw_resp, reverse('jobs:my_applications'))
        self.assertFalse(Application.objects.filter(pk=app.pk).exists())

    def test_admin_dashboard_access_control(self):
        # Anonymous user redirected to login
        anon_resp = self.client.get(reverse('jobs:admin_dashboard'))
        self.assertEqual(anon_resp.status_code, 302)

        # Regular candidate gets 403 Forbidden
        self.client.force_login(self.candidate)
        cand_resp = self.client.get(reverse('jobs:admin_dashboard'))
        self.assertEqual(cand_resp.status_code, 403)

        # Staff admin gets 200 OK
        self.client.force_login(self.admin_user)
        admin_resp = self.client.get(reverse('jobs:admin_dashboard'))
        self.assertEqual(admin_resp.status_code, 200)
        self.assertContains(admin_resp, 'Admin Dashboard')

    def test_admin_job_crud_and_application_status_update(self):
        self.client.force_login(self.admin_user)

        # Create job
        create_resp = self.client.post(
            reverse('jobs:admin_job_create'),
            {
                'title': 'Backend Engineer',
                'company': 'DataPulse',
                'location': 'Hyderabad',
                'job_type': 'full_time',
                'experience_level': 'fresher',
                'salary_range': '6 LPA',
                'skills_required': 'Python, Django',
                'deadline': (timezone.localdate() + timedelta(days=20)).isoformat(),
                'description': 'Backend role.',
                'responsibilities': 'Write APIs',
                'is_active': 'on',
            },
        )
        self.assertRedirects(create_resp, reverse('jobs:admin_job_list'))
        created_job = Job.objects.get(title='Backend Engineer')

        # Edit job
        edit_resp = self.client.post(
            reverse('jobs:admin_job_edit', args=[created_job.pk]),
            {
                'title': 'Backend Engineer II',
                'company': 'DataPulse',
                'location': 'Hyderabad',
                'job_type': 'full_time',
                'experience_level': 'fresher',
                'salary_range': '7 LPA',
                'skills_required': 'Python, Django, SQL',
                'deadline': (timezone.localdate() + timedelta(days=20)).isoformat(),
                'description': 'Updated description.',
                'responsibilities': 'Write APIs',
                'is_active': 'on',
            },
        )
        self.assertRedirects(edit_resp, reverse('jobs:admin_job_list'))
        created_job.refresh_from_db()
        self.assertEqual(created_job.title, 'Backend Engineer II')

        # Candidate applies, admin updates status, candidate sees update
        app = Application.objects.create(
            job=created_job,
            applicant=self.candidate,
            cover_letter='Please review.',
        )
        status_resp = self.client.post(
            reverse('jobs:admin_application_detail', args=[app.pk]),
            {'status': 'shortlisted', 'admin_notes': 'Interview scheduled Friday 11 AM'},
        )
        self.assertRedirects(
            status_resp, reverse('jobs:admin_application_detail', args=[app.pk])
        )
        app.refresh_from_db()
        self.assertEqual(app.status, 'shortlisted')

        # Admin can view users
        users_resp = self.client.get(reverse('jobs:admin_user_list'))
        self.assertEqual(users_resp.status_code, 200)
        self.assertContains(users_resp, 'Sneha Rao')

        # Admin deletes job
        del_resp = self.client.post(
            reverse('jobs:admin_job_delete', args=[created_job.pk])
        )
        self.assertRedirects(del_resp, reverse('jobs:admin_job_list'))
        self.assertFalse(Job.objects.filter(pk=created_job.pk).exists())
