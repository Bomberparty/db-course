from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('client', 'Клиент'),
        ('manager', 'Менеджер'),
        ('crew', 'Экипаж'),
        ('admin', 'Администратор'),
    ]
    
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='client',
        verbose_name='Роль'
    )
    phone = models.CharField(max_length=20, blank=True, verbose_name='Телефон')
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.username})"

    @property
    def is_manager(self):
        return self.role == 'manager'

    @property
    def is_crew(self):
        return self.role == 'crew'

    @property
    def is_admin(self):
        return self.role == 'admin'
