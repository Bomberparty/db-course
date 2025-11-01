from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, CreateView, DetailView
from django.urls import reverse_lazy
from .models import Flight, Ticket
from auth_app.models import CustomUser
from .forms import TicketForm
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.views import View


class TicketCancelView(LoginRequiredMixin, View):
    def post(self, request, pk):
        ticket = get_object_or_404(Ticket, pk=pk, user=request.user)

        if ticket.can_be_cancelled:
            ticket.cancel()
            messages.success(request, f'Билет на рейс {ticket.flight} успешно отменен.')
        else:
            messages.error(request, 'Невозможно отменить этот билет.')

        return redirect('tickets:profile')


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
    form_class = TicketForm
    template_name = 'tickets/purchase.jinja'
    success_url = reverse_lazy('tickets:profile')

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.flight = Flight.objects.get(pk=self.kwargs['flight_id'])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['flight'] = self.flight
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
