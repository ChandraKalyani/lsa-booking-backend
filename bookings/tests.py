from django.test import TestCase
from django.utils import timezone
from datetime import datetime
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status

from .models import LSA_Profile, Booking
from .serializers import BookingSerializer


class LSATest(TestCase):

    # Test 1: Create LSA profile
    def test_create_lsa_profile(self):
        user = User.objects.create_user(
            username='testlsa',
            password='test123'
        )

        lsa = LSA_Profile.objects.create(
            user=user,
            skills='Python, Django',
            bio='Backend developer',
            is_available=True
        )

        self.assertEqual(lsa.user.username, 'testlsa')
        self.assertEqual(lsa.skills, 'Python, Django')
        self.assertTrue(lsa.is_available)

    # Test 2: Create booking
    def test_create_booking(self):
        parent = User.objects.create_user(
            username='parent',
            password='test123'
        )

        lsa_user = User.objects.create_user(
            username='lsa',
            password='test123'
        )

        lsa = LSA_Profile.objects.create(
            user=lsa_user,
            skills='Python, Django',
            bio='Backend developer',
            is_available=True
        )

        booking = Booking.objects.create(
            parent=parent,
            lsa=lsa,
            start_time='2026-08-14 10:00:00',
            end_time='2026-08-14 11:00:00',
            status='pending'
        )

        self.assertEqual(booking.parent.username, 'parent')
        self.assertEqual(booking.lsa, lsa)
        self.assertEqual(booking.status, 'pending')

    # Test 3: Prevent double booking
    def test_prevent_double_booking(self):
        parent = User.objects.create_user(
            username='parent2',
            password='test123'
        )

        lsa_user = User.objects.create_user(
            username='lsa2',
            password='test123'
        )

        lsa = LSA_Profile.objects.create(
            user=lsa_user,
            skills='Python, Django',
            bio='Backend developer',
            is_available=True
        )

        Booking.objects.create(
            parent=parent,
            lsa=lsa,
            start_time='2026-08-14 10:00:00',
            end_time='2026-08-14 11:00:00',
            status='confirmed'
        )

        data = {
            'parent': parent.id,
            'lsa': lsa.id,
            'start_time': '2026-08-14 10:30:00',
            'end_time': '2026-08-14 11:30:00',
            'status': 'confirmed'
        }

        serializer = BookingSerializer(data=data)

        self.assertFalse(serializer.is_valid())

        self.assertIn(
            'This LSA is already booked for this time slot.',
            str(serializer.errors)
        )

    # Test 4: Confirmed booking
    def test_confirmed_booking(self):
        parent = User.objects.create_user(
            username='parent3',
            password='test123'
        )

        lsa_user = User.objects.create_user(
            username='lsa3',
            password='test123'
        )

        lsa = LSA_Profile.objects.create(
            user=lsa_user,
            skills='Python, Django',
            bio='Backend developer',
            is_available=True
        )

        booking = Booking.objects.create(
            parent=parent,
            lsa=lsa,
            start_time='2026-08-15 10:00:00',
            end_time='2026-08-15 11:00:00',
            status='confirmed'
        )

        self.assertEqual(booking.status, 'confirmed')


class AuthenticationTest(APITestCase):

    # Test 5: Unauthenticated user cannot access LSA API
    def test_unauthenticated_user_cannot_access_lsa(self):
        response = self.client.get('/api/lsa/')

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        # Test 6: Unauthenticated user cannot create booking
    def test_unauthenticated_user_cannot_create_booking(self):
        response = self.client.post(
            '/api/booking/',
            {},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    # Test 7: Authenticated user becomes booking parent
    def test_authenticated_user_creates_booking(self):
        parent = User.objects.create_user(
            username='authparent',
            password='test123'
        )

        lsa_user = User.objects.create_user(
            username='authlsa',
            password='test123'
        )

        lsa = LSA_Profile.objects.create(
            user=lsa_user,
            skills='Python, Django',
            bio='Backend developer',
            is_available=True
        )

        self.client.force_authenticate(user=parent)

        data = {
            'lsa': lsa.id,
            'start_time': '2026-08-16T10:00:00',
            'end_time': '2026-08-16T11:00:00',
            'status': 'pending'
        }

        response = self.client.post(
            '/api/booking/',
            data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        booking = Booking.objects.get(id=response.data['id'])

        self.assertEqual(
            booking.parent,
            parent
        )

        # Test 8: Cannot book unavailable LSA
    def test_cannot_book_unavailable_lsa(self):
        parent = User.objects.create_user(
            username='parent4',
            password='test123'
        )

        lsa_user = User.objects.create_user(
            username='lsa4',
            password='test123'
        )

        lsa = LSA_Profile.objects.create(
            user=lsa_user,
            skills='Python, Django',
            bio='Backend developer',
            is_available=False
        )

        self.client.force_authenticate(user=parent)

        data = {
            'lsa': lsa.id,
            'start_time': '2026-08-16T10:00:00',
            'end_time': '2026-08-16T11:00:00',
            'status': 'pending'
        }

        response = self.client.post(
            '/api/booking/',
            data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            'This LSA is currently unavailable.',
            str(response.data)
        )

        # Test 9: LSA search
    def test_lsa_search(self):
        user = User.objects.create_user(
            username='searchlsa',
            password='test123'
        )

        LSA_Profile.objects.create(
            user=user,
            skills='Python, Django',
            bio='Backend developer',
            is_available=True
        )

        self.client.force_authenticate(user=user)

        response = self.client.get('/api/lsa/')

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            len(response.data),
            1
        )

        # Test 10: LSA search by skills
    def test_lsa_search_by_skills(self):
        user1 = User.objects.create_user(
            username='pythonlsa',
            password='test123'
        )

        user2 = User.objects.create_user(
            username='javalsa',
            password='test123'
        )

        LSA_Profile.objects.create(
            user=user1,
            skills='Python, Django',
            bio='Python developer',
            is_available=True
        )

        LSA_Profile.objects.create(
            user=user2,
            skills='Java, Spring',
            bio='Java developer',
            is_available=True
        )

        self.client.force_authenticate(user=user1)

        response = self.client.get(
            '/api/lsa/?skills=Python'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            len(response.data),
            1
        )

        self.assertEqual(
            response.data[0]['skills'],
            'Python, Django'
        )

        # Test 11: Invalid booking time
    def test_invalid_booking_time(self):
        parent = User.objects.create_user(
            username='parent5',
            password='test123'
        )

        lsa_user = User.objects.create_user(
            username='lsa5',
            password='test123'
        )

        lsa = LSA_Profile.objects.create(
            user=lsa_user,
            skills='Python, Django',
            bio='Backend developer',
            is_available=True
        )

        self.client.force_authenticate(user=parent)

        data = {
            'lsa': lsa.id,
            'start_time': '2026-08-16T11:00:00',
            'end_time': '2026-08-16T10:00:00',
            'status': 'pending'
        }

        response = self.client.post(
            '/api/booking/',
            data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            'Start time must be before end time.',
            str(response.data)
        )

        # Test 11: Payment success confirms booking
    def test_payment_success_confirms_booking(self):

        parent = User.objects.create_user(
            username='paymentparent',
            password='test123'
        )

        lsa_user = User.objects.create_user(
            username='paymentlsa',
            password='test123'
        )

        lsa = LSA_Profile.objects.create(
            user=lsa_user,
            skills='Python, Django',
            bio='Backend developer',
            is_available=True
        )

        booking = Booking.objects.create(
            parent=parent,
            lsa=lsa,
            start_time='2026-08-17 10:00:00',
            end_time='2026-08-17 11:00:00',
            status='pending'
        )

        response = self.client.post(
            '/api/payments/webhook/',
            {
                'booking_id': booking.id,
                'status': 'success',
                'amount': '500.00',
                'transaction_id': 'TXN123'
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        booking.refresh_from_db()

        self.assertEqual(
            booking.status,
            'confirmed'
        )


    # Test 12: Payment failure fails booking
    def test_payment_failure_fails_booking(self):

        parent = User.objects.create_user(
            username='failedparent',
            password='test123'
        )

        lsa_user = User.objects.create_user(
            username='failedlsa',
            password='test123'
        )

        lsa = LSA_Profile.objects.create(
            user=lsa_user,
            skills='Python, Django',
            bio='Backend developer',
            is_available=True
        )

        booking = Booking.objects.create(
            parent=parent,
            lsa=lsa,
            start_time='2026-08-18 10:00:00',
            end_time='2026-08-18 11:00:00',
            status='pending'
        )

        response = self.client.post(
            '/api/payments/webhook/',
            {
                'booking_id': booking.id,
                'status': 'failed',
                'amount': '500.00',
                'transaction_id': 'TXN456'
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        booking.refresh_from_db()

        self.assertEqual(
            booking.status,
            'failed'
        )