from rest_framework import serializers
from .models import Airplane, Flight, Reservation
from django.utils import timezone
from datetime import timedelta

class AirplaneSerializer(serializers.ModelSerializer):
    class Meta:
        model = Airplane
        fields = '__all__'

class FlightSerializer(serializers.ModelSerializer):
    class Meta:
        model = Flight
        fields = '__all__'

    def validate(self, data):
        """
        Flight conflict check:
        Same airplane cannot have overlapping flights and
        must have at least 1 hour difference between flights.
        """
        airplane = data.get('airplane') or self.instance.airplane
        departure_time = data.get('departure_time') or self.instance.departure_time
        arrival_time = data.get('arrival_time') or self.instance.arrival_time

        qs = Flight.objects.filter(airplane=airplane)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)

        for f in qs:
            latest_start = max(departure_time, f.departure_time)
            earliest_end = min(arrival_time, f.arrival_time)
            overlap = (earliest_end - latest_start).total_seconds() > 0
            gap1 = abs((departure_time - f.arrival_time).total_seconds())
            gap2 = abs((f.departure_time - arrival_time).total_seconds())
            if overlap or gap1 < 3600 or gap2 < 3600:
                raise serializers.ValidationError(
                    f"Flight time conflicts with flight {f.flight_number} on same airplane."
                )
        return data

class ReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = '__all__'
        read_only_fields = ('reservation_code', 'created_at')

    def validate(self, data):
        """
        Occupancy check: flight capacity full?
        """
        flight = data.get('flight') or self.instance.flight
        current_count = flight.reservations.filter(status=True).count()
        if self.instance is None:
            if current_count >= flight.airplane.capacity:
                raise serializers.ValidationError("Flight capacity is full.")
        else:
            if 'flight' in data and data['flight'] != self.instance.flight:
                if data['flight'].reservations.filter(status=True).count() >= data['flight'].airplane.capacity:
                    raise serializers.ValidationError("Target flight capacity is full.")
        return data
