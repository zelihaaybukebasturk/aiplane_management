from django.shortcuts import render, get_object_or_404, redirect
from flights.models import Flight, Reservation
from django.contrib import messages

def home(request):
    return render(request, "website/home.html")

def flight_list(request):
    flights = Flight.objects.all().order_by('departure_time')
    return render(request, "website/flight_list.html", {"flights": flights})

def reserve(request, flight_id):
    flight = get_object_or_404(Flight, id=flight_id)

    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")

        if flight.reservations.filter(status=True).count() >= flight.airplane.capacity:
            messages.error(request, "Bu uçuş için kapasite dolu!")
            return redirect("reserve", flight_id=flight_id)

        Reservation.objects.create(
            passenger_name=name,
            passenger_email=email,
            flight=flight
        )

        messages.success(request, "Rezervasyon başarıyla oluşturuldu!")
        return redirect("flight_list")

    return render(request, "website/reserve.html", {"flight": flight})
