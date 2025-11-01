from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model

CustomUser = get_user_model()

@receiver(post_save, sender=CustomUser)
def set_superuser_role(sender, instance, created, **kwargs):
    if created and instance.is_superuser:
        instance.role = 'admin'
        # Сохраняем, но избегаем рекурсии
        CustomUser.objects.filter(pk=instance.pk).update(role='admin')