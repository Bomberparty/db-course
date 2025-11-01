from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, CreateView, DetailView
from django.urls import reverse_lazy
from .models import Flight, Ticket
from auth_app.models import CustomUser
from .forms import TicketForm


class FlightListView(ListView):
    model = Flight
    template_name = 'tickets/flight_list.jinja'
    context_object_name = 'flights'
    paginate_by = 10

    def get_queryset(self):
        flights = Flight.objects.using('default').filter(
            status='scheduled'
        ).order_by('departure_time')

        # Обогащаем данные из БД plane_mng
        from plane_mng.models import Aircraft, Airport

        for flight in flights:
            try:
                flight.aircraft_details = Aircraft.objects.using('planes_db').get(
                    registration_number=flight.aircraft_id
                )
                flight.departure_details = Airport.objects.using('planes_db').get(
                    code=flight.departure_airport_id
                )
                flight.arrival_details = Airport.objects.using('planes_db').get(
                    code=flight.arrival_airport_id
                )
            except (Aircraft.DoesNotExist, Airport.DoesNotExist):
                # Обработка случая, когда связанные объекты не найдены
                continue

        return flights


class TicketPurchaseView(LoginRequiredMixin, CreateView):
    model = Ticket
    form_class = TicketForm
    template_name = 'tickets/purchase.jinja'
    success_url = reverse_lazy('tickets:profile')

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.flight = Flight.objects.using('default').get(pk=self.kwargs['flight_id'])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['flight'] = self.flight

        # Добавляем данные из другой БД
        from plane_mng.models import Aircraft, Airport
        try:
            context['flight'].aircraft_details = Aircraft.objects.using('planes_db').get(
                registration_number=self.flight.aircraft_id
            )
            context['flight'].departure_details = Airport.objects.using('planes_db').get(
                code=self.flight.departure_airport_id
            )
            context['flight'].arrival_details = Airport.objects.using('planes_db').get(
                code=self.flight.arrival_airport_id
            )
        except (Aircraft.DoesNotExist, Airport.DoesNotExist):
            pass

        return context

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['flight'] = self.flight
        return kwargs

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.flight = self.flight
        return super().form_valid(form)


class ProfileView(LoginRequiredMixin, DetailView):
    model = CustomUser
    template_name = 'tickets/profile.jinja'
    context_object_name = 'user_profile'

    def get_object(self):
        return self.request.user