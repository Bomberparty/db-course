from django.urls import path
from django.views.defaults import permission_denied
from . import views
from .views import FlightCreateView, FlightUpdateView, FlightDeleteView

handler403 = permission_denied

urlpatterns = [
    # Aircraft
    path('', views.AircraftListView.as_view(), name='aircraft_list'),
    path('create/', views.AircraftCreateView.as_view(), name='aircraft_create'),
    path('<str:registration_number>/update/', views.AircraftUpdateView.as_view(), name='aircraft_update'),
    path('<str:registration_number>/delete/', views.AircraftDeleteView.as_view(), name='aircraft_delete'),
    
    # Airport
    path('airports/create/', views.AirportCreateView.as_view(), name='airport_create'),
    path('airports/<str:code>/delete/', views.AirportDeleteView.as_view(), name='airport_delete'),
    
    # AircraftModel
    path('models/create/', views.AircraftModelCreateView.as_view(), name='model_create'),
    path('models/<int:pk>/delete/', views.AircraftModelDeleteView.as_view(), name='model_delete'),

    # Crew
    path('flights/', views.FlightManagementView.as_view(), name='flight_management'),
    path('crew/schedule/', views.CrewScheduleView.as_view(), name='crew_schedule'),
    path('assign-crew/', views.AssignCrewView.as_view(), name='assign_crew'),

    path('flights/create/', FlightCreateView.as_view(), name='flight_create'),
    path('flights/<int:pk>/edit/', FlightUpdateView.as_view(), name='flight_update'),
    path('flights/<int:pk>/delete/', FlightDeleteView.as_view(), name='flight_delete'),
]