from django.contrib.auth.models import UserManager
from django.db import models
from django.contrib.auth.models import AbstractUser


class CustomUserManager(UserManager):
    def create_superuser(self, username, email=None, password=None, **extra_fields):
        # Устанавливаем роль администратора по умолчанию
        extra_fields.setdefault('role', 'admin')
        return super().create_superuser(username, email, password, **extra_fields)


class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('client', 'Клиент'),
        ('crew', 'Экипаж'),
        ('manager', 'Менеджер'),
        ('admin', 'Администратор'),
    ]
    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='client',
        verbose_name='Роль'
    )
    phone = models.CharField(max_length=20, blank=True, verbose_name='Телефон')

    # Добавляем кастомный менеджер
    objects = CustomUserManager()

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    @property
    def is_manager(self):
        return self.role in ['manager', 'admin']

    @property
    def is_crew(self):
        return self.role == 'crew'

    @property
    def is_admin(self):
        return self.role == 'admin'