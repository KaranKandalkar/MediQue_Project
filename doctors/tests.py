from django.test import TestCase
from accounts.models import CustomUser
from doctors.models import Department, DoctorProfile

class DoctorProfileTests(TestCase):
    """Test DoctorProfile model and shifting."""

    def setUp(self):
        self.dept = Department.objects.create(name='Cardiology', code='CARD')
        self.doc_user = CustomUser.objects.create_user(
            username='dr.smith',
            password='pass123',
            role=CustomUser.Role.DOCTOR,
            first_name='Alexander',
            last_name='Smith'
        )

    def test_doctor_profile_creation(self):
        doc = DoctorProfile.objects.create(
            user=self.doc_user,
            department=self.dept,
            specialization='Cardiology',
            room_number='101',
            avg_consultation_time=20
        )
        self.assertEqual(doc.user.first_name, 'Alexander')
        self.assertEqual(doc.department.name, 'Cardiology')

    def test_doctor_availability_toggle(self):
        doc = DoctorProfile.objects.create(
            user=self.doc_user,
            department=self.dept,
            is_available=True
        )
        self.assertTrue(doc.is_available)
        doc.is_available = False
        doc.save()
        doc.refresh_from_db()
        self.assertFalse(doc.is_available)

    def test_department_active_toggle(self):
        dept = Department.objects.create(name='Pediatrics', code='PEDI', is_active=True)
        self.assertTrue(dept.is_active)
        dept.is_active = False
        dept.save()
        dept.refresh_from_db()
        self.assertFalse(dept.is_active)
