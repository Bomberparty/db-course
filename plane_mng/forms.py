from django import forms
from tickets.models import CrewAssignment
from django.utils import timezone
from tickets.models import Flight
from django import forms
from tickets.models import Flight


class FlightForm(forms.ModelForm):
    class Meta:
        model = Flight
        fields = ['aircraft', 'departure_airport', 'arrival_airport',
                  'departure_time', 'arrival_time', 'base_price', 'status']
        widgets = {
            'departure_time': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'arrival_time': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'aircraft': forms.Select(attrs={'class': 'form-control'}),
            'departure_airport': forms.Select(attrs={'class': 'form-control'}),
            'arrival_airport': forms.Select(attrs={'class': 'form-control'}),
            'base_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


class CrewAssignmentForm(forms.ModelForm):
    class Meta:
        model = CrewAssignment
        fields = ['flight', 'crew_member', 'role']
        widgets = {
            'flight': forms.Select(attrs={'class': 'form-control'}),
            'crew_member': forms.Select(attrs={'class': 'form-control'}),
            'role': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['flight'].queryset = Flight.objects.filter(departure_time__gte=timezone.now())
