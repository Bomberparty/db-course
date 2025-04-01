from django import forms
from tickets.models import CrewAssignment
from django.utils import timezone
from tickets.models import Flight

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