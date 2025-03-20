from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, CreateView, DetailView
from django.urls import reverse_lazy
from .models import Flight, Ticket
from plane_mng.models import Airport
from auth_app.models import CustomUser

class FlightListView(ListView):
    model = Flight
    template_name = 'tickets/flight_list.jinja'
    context_object_name = 'flights'
    paginate_by = 10

    def get_queryset(self):
        return Flight.objects.filter(
            status='scheduled'
        ).order_by('departure_time')

class TicketPurchaseView(LoginRequiredMixin, CreateView):
    model = Ticket
    fields = ['seat_number']
    template_name = 'tickets/purchase.jinja'
    success_url = reverse_lazy('tickets:profile')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['flight'] = Flight.objects.get(pk=self.kwargs['flight_id'])
        return context

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['flight'] = Flight.objects.get(pk=self.kwargs['flight_id'])
        return kwargs
    
    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.flight = Flight.objects.get(pk=self.kwargs['flight_id'])
        return super().form_valid(form)

class ProfileView(LoginRequiredMixin, DetailView):
    model = CustomUser
    template_name = 'tickets/profile.jinja'
    context_object_name = 'user_profile'

    def get_object(self):
        return self.request.user