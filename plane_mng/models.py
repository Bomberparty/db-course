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