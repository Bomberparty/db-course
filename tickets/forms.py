from django import forms
from .models import Ticket

class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['seat_number']
        widgets = {
            'seat_number': forms.TextInput(attrs={'class': 'form-control'})
        }

    def __init__(self, *args, **kwargs):
        self.flight = kwargs.pop('flight')
        super().__init__(*args, **kwargs)

    def clean_seat_number(self):
        seat = self.cleaned_data['seat_number']
        if Ticket.objects.filter(flight=self.flight, seat_number=seat).exists():
            raise forms.ValidationError('Это место уже занято')
        return seat