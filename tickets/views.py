from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, CreateView, DetailView
from .models import Flight, Ticket
from .forms import TicketForm
from auth_app.models import CustomUser

class FlightListView(ListView):
    model = Flight
    template_name = 'tickets/flight_list.jinja'
    context_object_name = 'flights'
    paginate_by = 10

    def get_queryset(self):
        return Flight.objects.filter(status='scheduled').order_by('departure_time')


class TicketPurchaseView(LoginRequiredMixin, CreateView):
    model = Ticket
    form_class = TicketForm
    template_name = 'tickets/purchase.jinja'
    success_url = reverse_lazy('tickets:profile')

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.flight = get_object_or_404(Flight, pk=kwargs['flight_id'])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['flight'] = self.flight
        return context

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['flight'] = self.flight
        return kwargs

    def form_valid(self, form):
        form.instance.flight = self.flight
        form.instance.user = self.request.user
        return super().form_valid(form)


class TicketCancelView(LoginRequiredMixin, View):
    def post(self, request, pk):
        ticket = get_object_or_404(Ticket, pk=pk, user=request.user)
        flight_info = str(ticket.flight)
        ticket.delete()
        messages.success(request, f'Билет на рейс {flight_info} успешно отменен.')
        return redirect('tickets:profile')


class ProfileView(LoginRequiredMixin, DetailView):
    model = CustomUser
    template_name = 'tickets/profile.jinja'
    context_object_name = 'user_profile'

    def get_object(self):
        return self.request.user