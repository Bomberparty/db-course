from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from .models import Aircraft, Airport, AircraftModel
from django.shortcuts import get_object_or_404

# Aircraft CRUD
class AircraftListView(ListView):
    model = Aircraft
    template_name = 'plane_mng/aircraft_list.jinja'
    context_object_name = 'aircrafts'

class AircraftCreateView(CreateView):
    model = Aircraft
    template_name = 'plane_mng/aircraft_form.jinja'
    fields = ['registration_number', 'current_location', 'model', 'status']
    success_url = reverse_lazy('aircraft_list')

class AircraftUpdateView(UpdateView):
    model = Aircraft
    template_name = 'plane_mng/aircraft_form.jinja'
    fields = ['current_location', 'model', 'status']
    success_url = reverse_lazy('aircraft_list')

    def get_object(self, queryset=None):
        registration_number = self.kwargs.get('registration_number')
        return get_object_or_404(Aircraft, registration_number=registration_number)

class AircraftDeleteView(DeleteView):
    model = Aircraft
    template_name = 'plane_mng/aircraft_confirm_delete.jinja'
    success_url = reverse_lazy('aircraft_list')

    def get_object(self, queryset=None):
        registration_number = self.kwargs.get('registration_number')
        return get_object_or_404(Aircraft, registration_number=registration_number)

# Airport CRUD
class AirportCreateView(CreateView):
    model = Airport
    template_name = 'plane_mng/airport_form.jinja'
    fields = ['code', 'city']
    success_url = reverse_lazy('aircraft_list')

class AirportDeleteView(DeleteView):
    model = Airport
    template_name = 'plane_mng/confirm_delete.jinja'
    success_url = reverse_lazy('aircraft_list')

# AircraftModel CRUD
class AircraftModelCreateView(CreateView):
    model = AircraftModel
    template_name = 'plane_mng/model_form.jinja'
    fields = ['name', 'type', 'passenger_capacity', 'cargo_capacity']
    success_url = reverse_lazy('aircraft_list')

class AircraftModelDeleteView(DeleteView):
    model = AircraftModel
    template_name = 'plane_mng/confirm_delete.jinja'
    success_url = reverse_lazy('aircraft_list')