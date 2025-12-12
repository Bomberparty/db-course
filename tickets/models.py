from django.db import models
from django.conf import settings


class Flight(models.Model):
    FLIGHT_STATUS = [
        ('scheduled', 'Запланирован'),
        ('departed', 'Вылетел'),
        ('arrived', 'Прибыл'),
        ('cancelled', 'Отменен'),
    ]

    aircraft = models.ForeignKey(
        'plane_mng.Aircraft',
        on_delete=models.CASCADE,
        verbose_name='Воздушное судно'
    )
    departure_airport = models.ForeignKey(
        'plane_mng.Airport',
        on_delete=models.CASCADE,
        related_name='departures',
        verbose_name='Аэропорт вылета'
    )
    arrival_airport = models.ForeignKey(
        'plane_mng.Airport',
        on_delete=models.CASCADE,
        related_name='arrivals',
        verbose_name='Аэропорт назначения'
    )
    departure_time = models.DateTimeField(verbose_name='Время вылета')
    arrival_time = models.DateTimeField(verbose_name='Время прибытия')
    status = models.CharField(
        max_length=10,
        choices=FLIGHT_STATUS,
        default='scheduled',
        verbose_name='Статус'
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
            models.UniqueConstraint(
                fields=['aircraft', 'departure_time'],
                name='unique_aircraft_departure'
            )
        ]

    def __str__(self):
        return f"{self.departure_airport} → {self.arrival_airport} ({self.departure_time.strftime('%d.%m.%Y %H:%M')})"

    @property
    def available_seats(self):
        """Количество доступных мест на рейсе"""
        sold_tickets_count = self.tickets.count()
        return self.aircraft.model.passenger_capacity - sold_tickets_count

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.departure_time >= self.arrival_time:
            raise ValidationError('Время прибытия должно быть после времени вылета')
        if self.departure_airport == self.arrival_airport:
            raise ValidationError('Аэропорты вылета и назначения не могут совпадать')

    def save(self, *args, **kwargs):
        self.clean()
        if self.pk:
            original = Flight.objects.get(pk=self.pk)
        super().save(*args, **kwargs)


class Ticket(models.Model):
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
        verbose_name='Пользователь'
    )
    seat_number = models.CharField(max_length=10, verbose_name='Номер места')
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
        return f"Билет {self.seat_number} на рейс {self.flight}"


class CrewAssignment(models.Model):
    flight = models.ForeignKey(
        Flight,
        on_delete=models.CASCADE,
        related_name='crew_assignments',
        verbose_name='Рейс'
    )
    crew_member = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='Член экипажа'
    )
    role = models.CharField(max_length=100, verbose_name='Роль')

    class Meta:
        verbose_name = 'Назначение экипажа'
        verbose_name_plural = 'Назначения экипажа'

    def __str__(self):
        return f"{self.crew_member} - {self.role} на рейсе {self.flight}"


class FlightStatusLog(models.Model):
    flight = models.ForeignKey(
        Flight,
        on_delete=models.CASCADE,
        related_name='status_logs',
        verbose_name='Рейс'
    )
    old_status = models.CharField(max_length=10, verbose_name='Старый статус')
    new_status = models.CharField(max_length=10, verbose_name='Новый статус')
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name='Время изменения')
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='Кем изменен'
    )

    class Meta:
        verbose_name = 'Лог статуса рейса'
        verbose_name_plural = 'Логи статусов рейсов'
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.flight}: {self.old_status} → {self.new_status}"