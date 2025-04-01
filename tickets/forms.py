from django import forms
from .models import Ticket
from django.core.exceptions import ValidationError

class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['seat_number']
        widgets = {
            'seat_number': forms.TextInput(attrs={'class': 'form-control'})
        }

    def __init__(self, *args, **kwargs):
        # Извлекаем flight из kwargs
        self.flight = kwargs.pop('flight', None)
        # Вызываем конструктор базового класса без лишних аргументов
        super().__init__(*args, **kwargs)

    def clean_seat_number(self):
        seat = self.cleaned_data['seat_number']
        
        if not self.flight:
            raise ValidationError("Рейс не определен")

        if Ticket.objects.filter(flight=self.flight, seat_number=seat).exists():
            raise forms.ValidationError("Это место уже занято")
            
        if self.flight.available_seats <= 0:
            raise forms.ValidationError("Нет свободных мест на этот рейс")
            
        return seat