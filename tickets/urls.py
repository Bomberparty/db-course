from django.urls import path
from .views import FlightListView, TicketPurchaseView, ProfileView, TicketCancelView

app_name = 'tickets'
urlpatterns = [
    path('', FlightListView.as_view(), name='home'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('purchase/<int:flight_id>/', TicketPurchaseView.as_view(), name='purchase'),
    path('ticket/<int:pk>/cancel/', TicketCancelView.as_view(), name='ticket_cancel'),
]