from django.contrib import admin
from .models import Airport, AircraftModel, Aircraft

@admin.register(Airport)
class AirportAdmin(admin.ModelAdmin):
    pass

@admin.register(AircraftModel)
class AircraftModelAdmin(admin.ModelAdmin):
    pass

@admin.register(Aircraft)
class AircraftAdmin(admin.ModelAdmin):
    pass
