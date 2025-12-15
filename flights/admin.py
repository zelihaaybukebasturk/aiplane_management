from django.contrib import admin
from django import forms
from django.core.exceptions import ValidationError
from .models import Airplane, Flight, Reservation


class ReservationAdminForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = '__all__'

    def clean(self):
        cleaned_data = super().clean()
        flight = cleaned_data.get('flight')
        if flight and flight.reservations.filter(status=True).count() >= flight.airplane.capacity:
            raise ValidationError("Bu uçuşun kapasitesi dolu! Yeni rezervasyon eklenemez.")
        return cleaned_data

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ("id", "flight", "passenger_name", "email", "seat_number", "reservation_code")

class FlightAdminForm(forms.ModelForm):
    class Meta:
        model = Flight
        fields = '__all__'

    def clean(self):
        cleaned_data = super().clean()
        airplane = cleaned_data.get('airplane')
        departure_time = cleaned_data.get('departure_time')
        arrival_time = cleaned_data.get('arrival_time')
        flight_id = self.instance.pk

        if airplane and departure_time and arrival_time:
            other_flights = Flight.objects.filter(airplane=airplane).exclude(pk=flight_id)
            from datetime import timedelta
            for flight in other_flights:
                if (departure_time < flight.arrival_time + timedelta(hours=1)) and \
                   (arrival_time > flight.departure_time - timedelta(hours=1)):
                    raise ValidationError(f"Bu uçuş, aynı uçağın {flight.flight_number} uçuşuyla çakışıyor!")
        return cleaned_data

class FlightAdmin(admin.ModelAdmin):
    form = FlightAdminForm
    list_display = ('flight_number', 'departure', 'destination', 'departure_time', 'arrival_time', 'airplane')
    list_filter = ('departure', 'destination', 'departure_time')
    search_fields = ('flight_number', 'departure', 'destination')

admin.site.register(Flight, FlightAdmin)

admin.site.register(Airplane)
