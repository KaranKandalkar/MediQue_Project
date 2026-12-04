from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from accounts.models import CustomUser
from patients.models import PatientProfile

CustomUser = get_user_model()


class PatientProfileTests(TestCase):
    """Test PatientProfile model."""

    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='patient',
            password='pass123',
            role=CustomUser.Role.PATIENT,
            first_name='John',
            last_name='Doe',
        )

    def test_patient_profile_creation(self):
        profile = PatientProfile.objects.create(
            user=self.user,
            date_of_birth='1990-01-01',
            blood_group='A+',
            allergies='Penicillin',
            medical_history='Appendectomy 2010',
            emergency_contact='+1234567890',
        )
        self.assertEqual(profile.user, self.user)
        self.assertEqual(profile.blood_group, 'A+')
        self.assertEqual(profile.allergies, 'Penicillin')

    def test_patient_id_auto_generation(self):
        """Test patient_id is auto-generated on creation."""
        profile = PatientProfile.objects.create(user=self.user)
        self.assertTrue(profile.patient_id.startswith('PAT-'))
        self.assertGreater(len(profile.patient_id), 10)

    def test_patient_id_uniqueness(self):
        """Test patient_id is unique across profiles."""
        profile1 = PatientProfile.objects.create(user=self.user)

        user2 = CustomUser.objects.create_user(username='patient2', password='pass', role=CustomUser.Role.PATIENT)
        profile2 = PatientProfile.objects.create(user=user2)

        self.assertNotEqual(profile1.patient_id, profile2.patient_id)

    def test_str_representation(self):
        profile = PatientProfile.objects.create(user=self.user)
        self.assertIn('John Doe', str(profile))
        self.assertIn(profile.patient_id, str(profile))


class PatientProfileViewTests(TestCase):
    """Test patient-related views."""

    def setUp(self):
        self.client = Client()
        self.user = CustomUser.objects.create_user(
            username='patient',
            password='pass123',
            role=CustomUser.Role.PATIENT,
            first_name='John',
            last_name='Doe'
        )
        self.profile = PatientProfile.objects.create(
            user=self.user,
            date_of_birth='1990-01-01',
            blood_group='A+',
        )

    def test_patient_profile_view_requires_login(self):
        response = self.client.get(reverse('patients:patient_detail', kwargs={'pk': self.profile.pk}))
        self.assertEqual(response.status_code, 302)  # Redirect to login

    def test_patient_can_view_own_profile(self):
        self.client.login(username='patient', password='pass123')
        response = self.client.get(reverse('patients:patient_detail', kwargs={'pk': self.profile.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'John Doe')
        self.assertContains(response, 'A+')


class PatientMedicalHistoryTests(TestCase):
    """Test patient medical history tracking."""

    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='patient',
            password='pass123',
            role=CustomUser.Role.PATIENT,
        )
        self.profile = PatientProfile.objects.create(user=self.user)

    def test_allergies_field(self):
        self.profile.allergies = 'Peanuts, Shellfish'
        self.profile.save()
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.allergies, 'Peanuts, Shellfish')

    def test_medical_history_field(self):
        self.profile.medical_history = 'Diabetes Type 2, Hypertension'
        self.profile.save()
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.medical_history, 'Diabetes Type 2, Hypertension')

    def test_blood_group_choices(self):
        valid_groups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
        for group in valid_groups:
            self.profile.blood_group = group
            self.profile.save()
            self.profile.refresh_from_db()
            self.assertEqual(self.profile.blood_group, group)