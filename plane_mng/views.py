from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.shortcuts import get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Aircraft, Airport, AircraftModel
from .mixins import AdminRequiredMixin

# Aircraft CRUD
class AircraftListView(LoginRequiredMixin, AdminRequiredMixin, ListView):
    model = Aircraft
    template_name = 'plane_mng/aircraft_list.jinja'
    context_object_name = 'aircrafts'

class AircraftCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    model = Aircraft
    template_name = 'plane_mng/aircraft_form.jinja'
    fields = ['registration_number', 'current_location', 'model', 'status']
    success_url = reverse_lazy('aircraft_list')

class AircraftUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    model = Aircraft
    template_name = 'plane_mng/aircraft_form.jinja'
    fields = ['current_location', 'model', 'status']
    success_url = reverse_lazy('aircraft_list')

    def get_object(self, queryset=None):
        registration_number = self.kwargs.get('registration_number')
        return get_object_or_404(Aircraft, registration_number=registration_number)

class AircraftDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    model = Aircraft
    template_name = 'plane_mng/aircraft_confirm_delete.jinja'
    success_url = reverse_lazy('aircraft_list')

    def get_object(self, queryset=None):
        registration_number = self.kwargs.get('registration_number')
        return get_object_or_404(Aircraft, registration_number=registration_number)

# Airport CRUD
class AirportCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    model = Airport
    template_name = 'plane_mng/airport_form.jinja'
    fields = ['code', 'city']
    success_url = reverse_lazy('aircraft_list')

class AirportDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    model = Airport
    template_name = 'plane_mng/confirm_delete.jinja'
    success_url = reverse_lazy('aircraft_list')

# AircraftModel CRUD
class AircraftModelCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    model = AircraftModel
    template_name = 'plane_mng/model_form.jinja'
    fields = ['name', 'type', 'passenger_capacity', 'cargo_capacity']
    success_url = reverse_lazy('aircraft_list')

class AircraftModelDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    model = AircraftModel
    template_name = 'plane_mng/confirm_delete.jinja'
    success_url = reverse_lazy('aircraft_list')