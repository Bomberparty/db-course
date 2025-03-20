# planes/urls.py
from django.urls import path
from . import views

# app_name = 'planes'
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
]