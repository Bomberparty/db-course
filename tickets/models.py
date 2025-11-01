from django.db import models
from django.core.exceptions import ValidationError
from django.conf import settings


class Flight(models.Model):
    FLIGHT_STATUS = [
        ('scheduled', 'Запланирован'),
        ('departed', 'Вылетел'),
        ('arrived', 'Прибыл'),
        ('canceled', 'Отменен'),
    ]

    # Заменяем ForeignKey на CharField для хранения ключей из другой БД
    aircraft_id = models.CharField(
        max_length=10,
        verbose_name='Регистрационный номер ВС'
    )
    departure_airport_id = models.CharField(
        max_length=5,
        verbose_name='Код аэропорта вылета'
    )
    arrival_airport_id = models.CharField(
        max_length=5,
        verbose_name='Код аэропорта назначения'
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
                fields=['aircraft_id', 'departure_time'],
                name='unique_aircraft_departure'
            )
        ]

    def __str__(self):
        return f"{self.departure_airport_id} -> {self.arrival_airport_id} [{self.departure_time:%Y-%m-%d %H:%M}]"

    @property
    def aircraft(self):
        """Получить объект Aircraft из другой БД"""
        from plane_mng.models import Aircraft
        try:
            return Aircraft.objects.using('planes_db').get(
                registration_number=self.aircraft_id
            )
        except Aircraft.DoesNotExist:
            return None

    @property
    def departure_airport(self):
        """Получить объект Airport вылета из другой БД"""
        from plane_mng.models import Airport
        try:
            return Airport.objects.using('planes_db').get(code=self.departure_airport_id)
        except Airport.DoesNotExist:
            return None

    @property
    def arrival_airport(self):
        """Получить объект Airport назначения из другой БД"""
        from plane_mng.models import Airport
        try:
            return Airport.objects.using('planes_db').get(code=self.arrival_airport_id)
        except Airport.DoesNotExist:
            return None

    @property
    def available_seats(self):
        if self.aircraft and self.aircraft.model:
            return self.aircraft.model.passenger_capacity - self.tickets.count()
        return 0

    def clean(self):
        if self.departure_time >= self.arrival_time:
            raise ValidationError("Время вылета должно быть раньше прибытия!")

        # Проверяем существование связанных объектов в другой БД
        from plane_mng.models import Aircraft, Airport

        try:
            aircraft = Aircraft.objects.using('planes_db').get(
                registration_number=self.aircraft_id
            )
        except Aircraft.DoesNotExist:
            raise ValidationError("Самолет с указанным регистрационным номером не существует!")

        try:
            departure_airport = Airport.objects.using('planes_db').get(
                code=self.departure_airport_id
            )
        except Airport.DoesNotExist:
            raise ValidationError("Аэропорт вылета не существует!")

        try:
            arrival_airport = Airport.objects.using('planes_db').get(
                code=self.arrival_airport_id
            )
        except Airport.DoesNotExist:
            raise ValidationError("Аэропорт назначения не существует!")

        if aircraft.status != 'parked':
            raise ValidationError("Самолет недоступен для назначения!")

        if aircraft.current_location != departure_airport:
            raise ValidationError(
                f"Самолёт находится в {aircraft.current_location}, "
                f"но рейс начинается в {departure_airport}. "
                "Измените аэропорт вылета или переместите самолёт."
            )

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


class CrewAssignment(models.Model):
    flight = models.ForeignKey(
        'tickets.Flight',
        on_delete=models.CASCADE,
        related_name='crew_assignments',
        verbose_name='Рейс'
    )
    crew_member = models.ForeignKey(
        'auth_app.CustomUser',
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'crew'},
        verbose_name='Член экипажа'
    )
    role = models.CharField(
        max_length=100,
        verbose_name='Роль в экипаже'
    )

    class Meta:
        verbose_name = 'Назначение экипажа'
        verbose_name_plural = 'Назначения экипажа'
        constraints = [
            models.UniqueConstraint(
                fields=['flight', 'crew_member'],
                name='unique_crew_assignment'
            )
        ]


class FlightStatusLog(models.Model):
    flight = models.ForeignKey(
        'tickets.Flight',
        on_delete=models.CASCADE,
        related_name='status_logs',
        verbose_name='Рейс'
    )
    status = models.CharField(
        max_length=100,
        verbose_name='Статус'
    )
    timestamp = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Время изменения'
    )
    changed_by = models.ForeignKey(
        'auth_app.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='Кем изменено'
    )

    class Meta:
        verbose_name = 'Лог статуса рейса'
        verbose_name_plural = 'Логи статусов рейсов'
        ordering = ['-timestamp']