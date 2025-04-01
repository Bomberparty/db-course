from django.contrib import admin
from .models import Flight, Ticket

@admin.register(Flight)
class FlightAdmin(admin.ModelAdmin):
    pass

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    pass
