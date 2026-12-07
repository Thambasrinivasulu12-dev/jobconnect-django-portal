"""
Automated tests for the accounts app:
registration, login/logout, profile updates, and resume validation/management.
"""
import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import UserProfile

TEMP_MEDIA_ROOT = tempfile.mkdtemp(prefix='jobconnect_test_media_acc_')


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class AccountsFeatureTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def test_user_registration_creates_profile_and_logs_in(self):
        response = self.client.post(
            reverse('accounts:register'),
            {
                'username': 'priya_py',
                'first_name': 'Priya',
                'last_name': 'Verma',
                'email': 'priya@example.com',
                'password1': 'StrongPass@2026',
                'password2': 'StrongPass@2026',
            },
        )
        self.assertRedirects(response, reverse('accounts:profile'))
        user = User.objects.get(username='priya_py')
        self.assertTrue(UserProfile.objects.filter(user=user).exists())

    def test_duplicate_email_registration_rejected(self):
        User.objects.create_user(
            username='existing',
            email='dup@example.com',
            password='StrongPass@2026',
        )
        response = self.client.post(
            reverse('accounts:register'),
            {
                'username': 'newuser',
                'first_name': 'New',
                'last_name': 'User',
                'email': 'DUP@example.com',
                'password1': 'StrongPass@2026',
                'password2': 'StrongPass@2026',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'already exists')
        self.assertFalse(User.objects.filter(username='newuser').exists())

    def test_login_and_post_only_logout(self):
        User.objects.create_user(
            username='candidate1',
            email='cand1@example.com',
            password='StrongPass@2026',
        )
        login_resp = self.client.post(
            reverse('accounts:login'),
            {'username': 'candidate1', 'password': 'StrongPass@2026'},
        )
        self.assertRedirects(login_resp, reverse('jobs:job_list'))

        # GET logout should not be allowed (405)
        get_logout = self.client.get(reverse('accounts:logout'))
        self.assertEqual(get_logout.status_code, 405)

        # POST logout succeeds
        post_logout = self.client.post(reverse('accounts:logout'))
        self.assertRedirects(post_logout, reverse('jobs:home'))

    def test_profile_update_and_resume_validation(self):
        user = User.objects.create_user(
            username='cand_prof',
            email='prof@example.com',
            password='StrongPass@2026',
        )
        self.client.force_login(user)

        # Invalid file extension should be rejected
        bad_file = SimpleUploadedFile('malware.exe', b'binary', content_type='application/octet-stream')
        resp_bad = self.client.post(
            reverse('accounts:profile'),
            {
                'first_name': 'Alex',
                'last_name': 'Patel',
                'email': 'prof@example.com',
                'headline': 'Python Developer',
                'phone': '+91 9876543210',
                'location': 'Pune',
                'experience_years': 0,
                'education': 'B.Tech CS',
                'skills': 'Python, Django, SQL',
                'bio': 'Fresher developer',
                'resume': bad_file,
            },
        )
        self.assertEqual(resp_bad.status_code, 200)
        self.assertContains(resp_bad, 'Unsupported file format')

        # Valid PDF resume upload succeeds
        good_pdf = SimpleUploadedFile(
            'alex_resume.pdf',
            b'%PDF-1.4 fake pdf content',
            content_type='application/pdf',
        )
        resp_ok = self.client.post(
            reverse('accounts:profile'),
            {
                'first_name': 'Alex',
                'last_name': 'Patel',
                'email': 'prof@example.com',
                'headline': 'Python Developer',
                'phone': '+91 9876543210',
                'location': 'Pune',
                'experience_years': 0,
                'education': 'B.Tech CS',
                'skills': 'Python, Django, SQL',
                'bio': 'Fresher developer',
                'resume': good_pdf,
            },
        )
        self.assertRedirects(resp_ok, reverse('accounts:profile'))
        user.refresh_from_db()
        self.assertEqual(user.first_name, 'Alex')
        self.assertTrue(bool(user.profile.resume))
        self.assertEqual(user.profile.get_skills_list(), ['Python', 'Django', 'SQL'])

    def test_resume_manage_upload_and_delete(self):
        user = User.objects.create_user(
            username='cand_res',
            email='res@example.com',
            password='StrongPass@2026',
        )
        self.client.force_login(user)

        pdf = SimpleUploadedFile(
            'cv.pdf', b'%PDF-1.4 data', content_type='application/pdf'
        )
        upload_resp = self.client.post(
            reverse('accounts:resume_manage'),
            {'resume': pdf},
        )
        self.assertRedirects(upload_resp, reverse('accounts:resume_manage'))
        user.profile.refresh_from_db()
        self.assertTrue(bool(user.profile.resume))

        del_resp = self.client.post(reverse('accounts:delete_resume'))
        self.assertRedirects(del_resp, reverse('accounts:resume_manage'))
        user.profile.refresh_from_db()
        self.assertFalse(bool(user.profile.resume))
