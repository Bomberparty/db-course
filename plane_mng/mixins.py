from django.core.exceptions import PermissionDenied

class AdminRequiredMixin:
    """
    Миксин для проверки, что пользователь имеет роль "Администратор".
    """
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or not(request.user.is_admin):
            # Если пользователь не аутентифицирован или не администратор
            raise PermissionDenied("У вас нет прав для доступа к этой странице.")
        return super().dispatch(request, *args, **kwargs)

class ManagerRequiredMixin:
    """
    Миксин для проверки, что пользователь имеет роль "Менеджер".
    """
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or not(request.user.is_manager or request.user.is_admin):
            raise PermissionDenied("Доступ только для менеджеров")
        return super().dispatch(request, *args, **kwargs)

class CrewRequiredMixin:
    """
    Миксин для проверки, что пользователь имеет роль "Экипаж".
    """
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or not(request.user.is_crew or request.user.is_admin)  :
            raise PermissionDenied("Доступ только для членов экипажа")
        return super().dispatch(request, *args, **kwargs)