from django.contrib import admin
from django.urls import path, include
from rest_framework import routers
from flights.views import AirplaneViewSet, FlightViewSet, ReservationViewSet
from flights import views as flight_views

router = routers.DefaultRouter()
router.register(r'airplanes', AirplaneViewSet)
router.register(r'flights', FlightViewSet)
router.register(r'reservations', ReservationViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),

    path('', flight_views.app_view, name='home'), 
]
