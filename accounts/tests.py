from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from accounts.models import CustomUser
from patients.models import PatientProfile

CustomUser = get_user_model()


class CustomUserModelTests(TestCase):
    """Test CustomUser model and role helpers."""

    def test_create_user(self):
        user = CustomUser.objects.create_user(
            username='testuser',
            password='testpass123',
            role=CustomUser.Role.PATIENT,
            first_name='Test',
            last_name='User',
        )
        self.assertEqual(user.username, 'testuser')
        self.assertTrue(user.check_password('testpass123'))
        self.assertEqual(user.role, CustomUser.Role.PATIENT)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_create_superuser(self):
        admin = CustomUser.objects.create_superuser(
            username='admin',
            password='admin123',
            role=CustomUser.Role.ADMIN,
        )
        self.assertEqual(admin.username, 'admin')
        self.assertTrue(admin.check_password('admin123'))
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)
        self.assertEqual(admin.role, CustomUser.Role.ADMIN)

    def test_role_properties(self):
        admin = CustomUser.objects.create_user(username='admin', password='pass', role=CustomUser.Role.ADMIN)
        doctor = CustomUser.objects.create_user(username='doctor', password='pass', role=CustomUser.Role.DOCTOR)
        receptionist = CustomUser.objects.create_user(username='receptionist', password='pass', role=CustomUser.Role.RECEPTIONIST)
        patient = CustomUser.objects.create_user(username='patient', password='pass', role=CustomUser.Role.PATIENT)

        self.assertTrue(admin.is_admin_role)
        self.assertTrue(doctor.is_doctor_role)
        self.assertTrue(receptionist.is_receptionist_role)
        self.assertTrue(patient.is_patient_role)

    def test_display_name(self):
        user = CustomUser.objects.create_user(
            username='test',
            password='pass',
            first_name='John',
            last_name='Doe',
        )
        self.assertEqual(user.display_name, 'John Doe')

        user_no_name = CustomUser.objects.create_user(username='test2', password='pass')
        self.assertEqual(user_no_name.display_name, 'test2')


class PatientRegistrationTests(TestCase):
    """Test patient self-registration flow."""

    def setUp(self):
        self.client = Client()

    def test_registration_page_accessible(self):
        response = self.client.get(reverse('accounts:register'))
        self.assertEqual(response.status_code, 200)

    def test_register_patient_creates_user_and_profile(self):
        response = self.client.post(reverse('accounts:register'), {
            'username': 'newpatient',
            'password1': 'SecurePass123!',
            'password2': 'SecurePass123!',
            'first_name': 'New',
            'last_name': 'Patient',
            'email': 'new@patient.com',
            'phone_number': '+1234567890',
            'gender': 'M',
            'date_of_birth': '1990-01-01',
            'blood_group': 'A+',
        })
        self.assertEqual(response.status_code, 302)  # Redirect after success
        self.assertTrue(CustomUser.objects.filter(username='newpatient').exists())
        user = CustomUser.objects.get(username='newpatient')
        self.assertTrue(PatientProfile.objects.filter(user=user).exists())
        profile = PatientProfile.objects.get(user=user)
        self.assertEqual(profile.blood_group, 'A+')

    def test_register_duplicate_username_fails(self):
        CustomUser.objects.create_user(username='existing', password='pass', role=CustomUser.Role.PATIENT)
        response = self.client.post(reverse('accounts:register'), {
            'username': 'existing',
            'password1': 'Patient123!',
            'password2': 'Patient123!',
            'first_name': 'New',
            'last_name': 'Patient',
            'email': 'new@patient.com',
            'phone_number': '+1234567890',
            'gender': 'M',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'already exists')

    def test_register_password_mismatch_fails(self):
        response = self.client.post(reverse('accounts:register'), {
            'username': 'newuser',
            'password1': 'Pass123!',
            'password2': 'Different123!',
            'first_name': 'New',
            'last_name': 'User',
            'email': 'new@user.com',
            'phone_number': '+1234567890',
            'gender': 'M',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'password')


class LoginTests(TestCase):
    """Test login and logout flows."""

    def setUp(self):
        self.client = Client()
        self.user = CustomUser.objects.create_user(
            username='testuser',
            password='testpass123',
            role=CustomUser.Role.PATIENT,
        )

    def test_login_success(self):
        response = self.client.post(reverse('accounts:login'), {
            'username': 'testuser',
            'password': 'testpass123',
        })
        self.assertEqual(response.status_code, 302)  # Redirect to dashboard

    def test_login_failure(self):
        response = self.client.post(reverse('accounts:login'), {
            'username': 'testuser',
            'password': 'wrongpass',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Please enter a correct username and password')

    def test_logout(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('accounts:logout'))
        self.assertEqual(response.status_code, 302)
        self.assertFalse('_auth_user_id' in self.client.session)


class DecoratorTests(TestCase):
    """Test RBAC decorators."""

    def setUp(self):
        self.client = Client()
        self.admin = CustomUser.objects.create_user(username='admin', password='pass', role=CustomUser.Role.ADMIN)
        self.doctor = CustomUser.objects.create_user(username='doctor', password='pass', role=CustomUser.Role.DOCTOR)
        self.receptionist = CustomUser.objects.create_user(username='receptionist', password='pass', role=CustomUser.Role.RECEPTIONIST)
        self.patient = CustomUser.objects.create_user(username='patient', password='pass', role=CustomUser.Role.PATIENT)

    def test_admin_required_decorator(self):
        self.client.login(username='patient', password='pass')
        response = self.client.get(reverse('dashboard:admin'))
        self.assertEqual(response.status_code, 302)  # Redirect to login/unauthorized

    def test_doctor_required_decorator(self):
        self.client.login(username='receptionist', password='pass')
        response = self.client.get(reverse('dashboard:doctor'))
        self.assertEqual(response.status_code, 302)

    def test_receptionist_required_decorator(self):
        self.client.login(username='doctor', password='pass')
        response = self.client.get(reverse('dashboard:receptionist'))
        self.assertEqual(response.status_code, 302)

    def test_patient_required_decorator(self):
        self.client.login(username='doctor', password='pass')
        response = self.client.get(reverse('dashboard:patient'))
        self.assertEqual(response.status_code, 302)
