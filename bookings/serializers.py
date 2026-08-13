from rest_framework import serializers
from .models import LSA_Profile, Booking


class LSASerializer(serializers.ModelSerializer):

    class Meta:
        model = LSA_Profile
        fields = '__all__'

class BookingSerializer(serializers.ModelSerializer):

    class Meta:
        model = Booking
        fields = '__all__'
        read_only_fields = ['parent']

    def validate(self, data):

        if data['start_time'] >= data['end_time']:
            raise serializers.ValidationError(
                "Start time must be before end time."
            )

        overlap = Booking.objects.filter(
            lsa=data['lsa'],
            status='confirmed',
            start_time__lt=data['end_time'],
            end_time__gt=data['start_time']
        ).exists()

        if overlap:
            raise serializers.ValidationError(
                "This LSA is already booked for this time slot."
            )

        if not data['lsa'].is_available:
            raise serializers.ValidationError(
                "This LSA is currently unavailable."
            )

        return data