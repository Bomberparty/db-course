from django.db import models
from django.core.validators import RegexValidator


class Airport(models.Model):
    """Модель аэропорта"""
    code = models.CharField(
        max_length=5,
        unique=True,
        primary_key=True,
        verbose_name='Код аэропорта'
    )
    city = models.CharField(max_length=100, verbose_name='Город')

    class Meta:
        verbose_name = 'Аэропорт'
        verbose_name_plural = 'Аэропорты'
        ordering = ['city']

    def __str__(self):
        return f"{self.city} ({self.code})"

    def get_departure_flights(self):
        """Получить рейсы вылета из другой БД"""
        from tickets.models import Flight
        return Flight.objects.using('default').filter(departure_airport_id=self.code)

    def get_arrival_flights(self):
        """Получить рейсы прибытия из другой БД"""
        from tickets.models import Flight
        return Flight.objects.using('default').filter(arrival_airport_id=self.code)


class AircraftModel(models.Model):
    """Модель модели воздушного судна"""
    TYPE_CHOICES = [
        ('cargo', 'Грузовой'),
        ('passenger', 'Пассажирский'),
        ('combi', 'Грузопассажирский'),
    ]

    name = models.CharField(max_length=100, verbose_name='Название модели')
    type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        verbose_name='Тип судна'
    )
    passenger_capacity = models.PositiveIntegerField(
        default=0,
        verbose_name='Пассажировместимость'
    )
    cargo_capacity = models.PositiveIntegerField(
        default=0,
        verbose_name='Грузовместимость (кг)'
    )

    class Meta:
        verbose_name = 'Модель ВС'
        verbose_name_plural = 'Модели ВС'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.get_type_display()})"


class Aircraft(models.Model):
    """Модель воздушного судна"""
    STATUS_CHOICES = [
        ('in_flight', 'В полёте'),
        ('parked', 'На стоянке'),
        ('awaiting', 'В ожидании рейса'),
    ]

    registration_number = models.CharField(
        max_length=10,
        unique=True,
        validators=[
            RegexValidator(
                regex=r'^RA-[0-9]{7}$',
                message='Номер должен быть в формате RA-XXXXXXX (7 цифр)'
            )
        ],
        verbose_name='Регистрационный номер'
    )
    current_location = models.ForeignKey(
        Airport,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='aircrafts',
        verbose_name='Текущее местоположение'
    )
    model = models.ForeignKey(
        AircraftModel,
        on_delete=models.CASCADE,
        related_name='aircrafts',
        verbose_name='Модель ВС'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='parked',
        verbose_name='Статус'
    )

    class Meta:
        verbose_name = 'Воздушное судно'
        verbose_name_plural = 'Воздушные суда'
        ordering = ['registration_number']

    def __str__(self):
        return self.registration_number

    def get_flights(self):
        """Получить рейсы этого ВС из другой БД"""
        from tickets.models import Flight
        return Flight.objects.using('default').filter(aircraft_id=self.registration_number)