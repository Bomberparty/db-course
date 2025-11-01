from django.urls import path
from . import views
from .views import TicketCancelView

app_name = 'tickets'

urlpatterns = [
    path('', views.FlightListView.as_view(), name='home'),
    path('purchase/<int:flight_id>/', views.TicketPurchaseView.as_view(), name='purchase'),
    path('profile/', views.ProfileView.as_view(), name='profile'),

    path('ticket/<int:pk>/cancel/', TicketCancelView.as_view(), name='ticket_cancel'),
]
