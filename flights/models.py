from django.db import models
from django.utils import timezone
import string, random
from django.core.exceptions import ValidationError
from datetime import timedelta
from django.core.mail import send_mail

def generate_reservation_code(length=6):
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choices(chars, k=length))

class Airplane(models.Model):
    tail_number = models.CharField(max_length=20)
    model = models.CharField(max_length=100)
    capacity = models.PositiveIntegerField()
    production_year = models.PositiveIntegerField()
    status = models.BooleanField(default=True)  # aktif mi?

    def __str__(self):
        return f"{self.tail_number} - {self.model}"

class Flight(models.Model):
    flight_number = models.CharField(max_length=50)
    departure = models.CharField(max_length=200)
    destination = models.CharField(max_length=200)
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    airplane = models.ForeignKey(Airplane, on_delete=models.CASCADE, related_name='flights')

    def clean(self):
        other_flights = Flight.objects.filter(airplane=self.airplane).exclude(pk=self.pk)
        for flight in other_flights:
            if (self.departure_time < flight.arrival_time + timedelta(hours=1)) and \
               (self.arrival_time > flight.departure_time - timedelta(hours=1)):
                raise ValidationError(
                    f"This flight conflicts with another flight ({flight.flight_number}) of the same airplane."
                )

    def save(self, *args, **kwargs):
        self.clean()  
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.flight_number} {self.departure} -> {self.destination}"

class Reservation(models.Model):
    flight = models.ForeignKey(Flight, on_delete=models.CASCADE)
    passenger_name = models.CharField(max_length=100)
    email = models.EmailField()
    seat_number = models.PositiveIntegerField(null=True, blank=True) 
    reservation_code = models.CharField(max_length=10, unique=True, blank=True)

    def save(self, *args, **kwargs):
        if Reservation.objects.filter(flight=self.flight).count() >= self.flight.airplane.capacity:
            raise ValidationError("Cannot create reservation: Flight capacity full.")

        if not self.seat_number:
            used = list(
                Reservation.objects.filter(flight=self.flight)
                .values_list("seat_number", flat=True)
            )
            all_seats = list(range(1, self.flight.airplane.capacity + 1))
            available = [s for s in all_seats if s not in used]

            if not available:
                raise ValidationError("No available seats.")

            self.seat_number = available[0]  

        if not self.reservation_code:
            import random, string
            self.reservation_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

        super().save(*args, **kwargs)


