from django.db import models
from django.core.exceptions import ValidationError
from plane_mng.models import Aircraft, Airport
from django.conf import settings

class Flight(models.Model):
    FLIGHT_STATUS = [
        ('scheduled', 'Запланирован'),
        ('departed', 'Вылетел'),
        ('arrived', 'Прибыл'),
        ('canceled', 'Отменен'),
    ]
    
    aircraft = models.ForeignKey(
        Aircraft,
        on_delete=models.PROTECT,
        related_name='flights',
        verbose_name='Воздушное судно'
    )
    departure_airport = models.ForeignKey(
        Airport,
        on_delete=models.PROTECT,
        related_name='departures',
        verbose_name='Аэропорт вылета'
    )
    arrival_airport = models.ForeignKey(
        Airport,
        on_delete=models.PROTECT,
        related_name='arrivals',
        verbose_name='Аэропорт назначения'
    )
    departure_time = models.DateTimeField(verbose_name='Время вылета')
    arrival_time = models.DateTimeField(verbose_name='Время прибытия')
    status = models.CharField(
        max_length=20,
        choices=FLIGHT_STATUS,
        default='scheduled',
        verbose_name='Статус рейса'
    )
    base_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Базовая цена'
    )

    class Meta:
        verbose_name = 'Рейс'
        verbose_name_plural = 'Рейсы'
        ordering = ['-departure_time']
        constraints = [
            models.CheckConstraint(
                check=models.Q(departure_time__lt=models.F('arrival_time')),
                name='departure_before_arrival'
            ),
            models.UniqueConstraint(
                fields=['aircraft', 'departure_time'],
                name='unique_aircraft_departure'
            )
        ]

    def __str__(self):
        return f"{self.departure_airport} -> {self.arrival_airport} [{self.departure_time:%Y-%m-%d %H:%M}]"

    def available_seats(self):
        return self.aircraft.model.passenger_capacity - self.tickets.count()

    def clean(self):
        if self.arrival_time <= self.departure_time:
            raise ValidationError("Время прибытия должно быть позже времени вылета")
        
    def save(self, *args, **kwargs):
        if self.pk:
            original = Flight.objects.get(pk=self.pk)
            if original.status != self.status:
                FlightStatusLog.objects.create(
                    flight=self,
                    status=self.status,
                    changed_by=self._request_user if hasattr(self, '_request_user') else None
                )
        super().save(*args, **kwargs)

class Ticket(models.Model):
    TICKET_STATUS = [
        ('booked', 'Забронирован'),
        ('paid', 'Оплачен'),
        ('canceled', 'Отменен'),
    ]
    
    flight = models.ForeignKey(
        Flight,
        on_delete=models.CASCADE,
        related_name='tickets',
        verbose_name='Рейс'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tickets',
        verbose_name='Пассажир'
    )
    seat_number = models.CharField(max_length=10, verbose_name='Номер места')
    status = models.CharField(
        max_length=20,
        choices=TICKET_STATUS,
        default='booked',
        verbose_name='Статус'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')

    class Meta:
        verbose_name = 'Билет'
        verbose_name_plural = 'Билеты'
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['flight', 'seat_number'],
                name='unique_flight_seat'
            )
        ]

    def __str__(self):
        return f"Билет #{self.id} - {self.flight}"