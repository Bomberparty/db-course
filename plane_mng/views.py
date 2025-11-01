from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.shortcuts import get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Aircraft, Airport, AircraftModel
from tickets.models import CrewAssignment
from django.utils import timezone
from .mixins import ManagerRequiredMixin, CrewRequiredMixin
from .forms import CrewAssignmentForm
from django.urls import reverse_lazy
from tickets.models import Flight
from .forms import FlightForm


class FlightCreateView(LoginRequiredMixin, ManagerRequiredMixin, CreateView):
    model = Flight
    form_class = FlightForm
    template_name = 'plane_mng/flight_form.jinja'
    success_url = reverse_lazy('flight_management')

    def form_valid(self, form):
        # Можно добавить дополнительную логику при создании рейса
        return super().form_valid(form)


class FlightUpdateView(LoginRequiredMixin, ManagerRequiredMixin, UpdateView):
    model = Flight
    form_class = FlightForm
    template_name = 'plane_mng/flight_form.jinja'
    success_url = reverse_lazy('flight_management')


class FlightDeleteView(LoginRequiredMixin, ManagerRequiredMixin, DeleteView):
    model = Flight
    template_name = 'plane_mng/flight_confirm_delete.jinja'
    success_url = reverse_lazy('flight_management')


# Aircraft CRUD
class AircraftListView(LoginRequiredMixin, ManagerRequiredMixin, ListView):
    model = Aircraft
    template_name = 'plane_mng/aircraft_list.jinja'
    context_object_name = 'aircrafts'


class AircraftCreateView(LoginRequiredMixin, ManagerRequiredMixin, CreateView):
    model = Aircraft
    template_name = 'plane_mng/aircraft_form.jinja'
    fields = ['registration_number', 'current_location', 'model', 'status']
    success_url = reverse_lazy('aircraft_list')


class AircraftUpdateView(LoginRequiredMixin, ManagerRequiredMixin, UpdateView):
    model = Aircraft
    template_name = 'plane_mng/aircraft_form.jinja'
    fields = ['current_location', 'model', 'status']
    success_url = reverse_lazy('aircraft_list')

    def get_object(self, queryset=None):
        registration_number = self.kwargs.get('registration_number')
        return get_object_or_404(Aircraft, registration_number=registration_number)


class AircraftDeleteView(LoginRequiredMixin, ManagerRequiredMixin, DeleteView):
    model = Aircraft
    template_name = 'plane_mng/aircraft_confirm_delete.jinja'
    success_url = reverse_lazy('aircraft_list')

    def get_object(self, queryset=None):
        registration_number = self.kwargs.get('registration_number')
        return get_object_or_404(Aircraft, registration_number=registration_number)


# Airport CRUD
class AirportCreateView(LoginRequiredMixin, ManagerRequiredMixin, CreateView):
    model = Airport
    template_name = 'plane_mng/airport_form.jinja'
    fields = ['code', 'city']
    success_url = reverse_lazy('aircraft_list')


class AirportDeleteView(LoginRequiredMixin, ManagerRequiredMixin, DeleteView):
    model = Airport
    template_name = 'plane_mng/confirm_delete.jinja'
    success_url = reverse_lazy('aircraft_list')


# AircraftModel CRUD
class AircraftModelCreateView(LoginRequiredMixin, ManagerRequiredMixin, CreateView):
    model = AircraftModel
    template_name = 'plane_mng/model_form.jinja'
    fields = ['name', 'type', 'passenger_capacity', 'cargo_capacity']
    success_url = reverse_lazy('aircraft_list')


class AircraftModelDeleteView(LoginRequiredMixin, ManagerRequiredMixin, DeleteView):
    model = AircraftModel
    template_name = 'plane_mng/confirm_delete.jinja'
    success_url = reverse_lazy('aircraft_list')


class FlightManagementView(LoginRequiredMixin, ManagerRequiredMixin, ListView):
    model = Flight
    template_name = 'plane_mng/flight_management.jinja'
    context_object_name = 'flights'

    def get_queryset(self):
        return Flight.objects.all().order_by('-departure_time')


class CrewScheduleView(LoginRequiredMixin, CrewRequiredMixin, ListView):
    template_name = 'plane_mng/crew_schedule.jinja'
    context_object_name = 'assignments'

    def get_queryset(self):
        return CrewAssignment.objects.filter(
            crew_member=self.request.user,
            flight__departure_time__gte=timezone.now()
        ).select_related('flight')


class AssignCrewView(LoginRequiredMixin, ManagerRequiredMixin, CreateView):
    model = CrewAssignment
    form_class = CrewAssignmentForm
    template_name = 'plane_mng/assign_crew.jinja'
    success_url = reverse_lazy('planes:flight_management')

    def get_initial(self):
        initial = super().get_initial()
        flight_id = self.request.GET.get('flight')
        if flight_id:
            initial['flight'] = get_object_or_404(Flight, id=flight_id)
        return initial
