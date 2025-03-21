from django.core.exceptions import PermissionDenied

class AdminRequiredMixin:
    """
    Миксин для проверки, что пользователь имеет роль "Администратор".
    """
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role != 'admin':
            # Если пользователь не аутентифицирован или не администратор
            raise PermissionDenied("У вас нет прав для доступа к этой странице.")
        return super().dispatch(request, *args, **kwargs)