from django.test import TestCase
from hospital_resources.models import HospitalResource

class HospitalResourceTests(TestCase):
    """Test HospitalResource model."""

    def test_resource_creation(self):
        res = HospitalResource.objects.create(
            name='ICU Bay 1',
            resource_type='ICU',
            room_number='ICU-1',
            status='AVAILABLE'
        )
        self.assertEqual(res.name, 'ICU Bay 1')
        self.assertEqual(res.resource_type, 'ICU')
        self.assertEqual(res.status, 'AVAILABLE')

    def test_resource_status_transitions(self):
        res = HospitalResource.objects.create(
            name='Room 101',
            resource_type='ROOM',
            room_number='R-101',
            status='AVAILABLE'
        )

        # Occupy
        res.status = 'OCCUPIED'
        res.save()
        self.assertEqual(res.status, 'OCCUPIED')

        # Maintenance
        res.status = 'MAINTENANCE'
        res.save()
        self.assertEqual(res.status, 'MAINTENANCE')
