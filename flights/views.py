from rest_framework import viewsets
from .models import Airplane, Flight, Reservation
from .serializers import AirplaneSerializer, FlightSerializer, ReservationSerializer
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from django_filters import rest_framework as filters
from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import render, redirect
from .models import Flight, Reservation
from django.core.mail import send_mail
from django.db.models import Q
from django.conf import settings

class AirplaneViewSet(viewsets.ModelViewSet):
    queryset = Airplane.objects.all()
    serializer_class = AirplaneSerializer

    @action(detail=True, methods=['get'])
    def flights(self, request, pk=None):
        airplane = self.get_object()
        flights = airplane.flights.all()
        serializer = FlightSerializer(flights, many=True)
        return Response(serializer.data)

class FlightFilter(filters.FilterSet):
    departure_time = filters.DateFromToRangeFilter()
    arrival_time = filters.DateFromToRangeFilter()

    class Meta:
        model = Flight
        fields = ['departure', 'destination', 'departure_time', 'arrival_time']

class FlightViewSet(viewsets.ModelViewSet):
    queryset = Flight.objects.all()
    serializer_class = FlightSerializer
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = FlightFilter

class ReservationViewSet(viewsets.ModelViewSet):
    queryset = Reservation.objects.all()
    serializer_class = ReservationSerializer

def app_view(request):
    flights = Flight.objects.all()

    departure = request.GET.get('departure', '').strip()
    destination = request.GET.get('destination', '').strip()
    date = request.GET.get('date', '').strip()

    if departure:
        flights = flights.filter(departure__icontains=departure)
    if destination:
        flights = flights.filter(destination__icontains=destination)
    if date: 
        flights = flights.filter(departure_time__date=date)

    for flight in flights:
        flight.is_full = flight.reservation_set.count() >= flight.airplane.capacity

    if request.method == "POST":
        flight_id = request.POST.get("flight_id")
        name = request.POST.get("name")
        email = request.POST.get("email")

        flight = Flight.objects.get(id=flight_id)
        if flight.reservation_set.count() >= flight.airplane.capacity:
            return render(request, "flights/app.html", {
                "flights": flights,
                "error": "Bu uçuş dolu."
            })

        reservation = Reservation.objects.create(
            flight=flight,
            passenger_name=name,
            email=email
        )

        send_mail(
            subject="Uçuş Rezervasyonunuz Onaylandı",
            message=(
                f"Merhaba {name},\n\n"
                f"Rezervasyonunuz başarıyla oluşturuldu!\n"
                f"Uçuş: {flight.departure} → {flight.destination}\n"
                f"Kalkış: {flight.departure_time}\n"
                f"Varış: {flight.arrival_time}\n"
                f"Koltuk No: {reservation.seat_number}\n"
                f"Rezervasyon Kodu: {reservation.reservation_code}\n\n"
                f"İyi uçuşlar!"
            ),
            from_email="noreply@example.com",
            recipient_list=[email],
            fail_silently=False,
        )

        return render(request, "flights/success.html", {
            "code": reservation.reservation_code,
            "seat": reservation.seat_number,
        })

    return render(request, "flights/app.html", {"flights": flights})

