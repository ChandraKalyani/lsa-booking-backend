from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated

from .models import LSA_Profile, Booking, Payment
from .serializers import LSASerializer, BookingSerializer


class LSASearchView(generics.ListAPIView):

    serializer_class = LSASerializer

    def get_queryset(self):

        query = self.request.query_params.get('skills')

        queryset = LSA_Profile.objects.select_related('user').all()

        if query:
            queryset = queryset.filter(
                skills__icontains=query
            )

        return queryset


class BookingCreateView(generics.CreateAPIView):

    queryset = Booking.objects.all()
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(parent=self.request.user)


class PaymentWebhookView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        booking_id = request.data.get('booking_id')
        payment_status = request.data.get('status')
        transaction_id = request.data.get('transaction_id')
        amount = request.data.get('amount')

        if not booking_id or not payment_status:
            return Response(
                {'error': 'booking_id and status are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            booking = Booking.objects.get(id=booking_id)

        except Booking.DoesNotExist:
            return Response(
                {'error': 'Booking not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if payment_status not in ['success', 'failed']:
            return Response(
                {'error': 'Invalid payment status.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Create or update payment record
        payment, created = Payment.objects.update_or_create(
            booking=booking,
            defaults={
                'amount': amount or 0,
                'status': payment_status,
                'transaction_id': transaction_id
            }
        )

        # Update booking based on payment result
        if payment_status == 'success':
            booking.status = 'confirmed'
        else:
            booking.status = 'failed'

        booking.save(update_fields=['status'])

        return Response(
            {
                'message': 'Payment processed successfully.',
                'booking_id': booking.id,
                'booking_status': booking.status,
                'payment_status': payment.status
            },
            status=status.HTTP_200_OK
        )