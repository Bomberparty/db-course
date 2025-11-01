class DatabaseRouter:
    """
    Роутер для распределения моделей по разным БД
    """

    def db_for_read(self, model, **hints):
        if model._meta.app_label == 'plane_mng':
            return 'planes_db'
        return 'default'

    def db_for_write(self, model, **hints):
        if model._meta.app_label == 'plane_mng':
            return 'planes_db'
        return 'default'

    def allow_relation(self, obj1, obj2, **hints):
        """
        Разрешаем отношения между объектами из разных БД
        """
        # Разрешаем отношения между объектами из одних и тех же приложений
        if obj1._meta.app_label == obj2._meta.app_label:
            return True
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """
        Определяем, где мигрировать модели
        """
        # Стандартные приложения Django только в default БД
        if app_label in ['admin', 'auth', 'contenttypes', 'sessions']:
            return db == 'default'

        # Наши приложения
        if app_label == 'plane_mng':
            return db == 'planes_db'
        elif app_label in ['auth_app', 'tickets']:
            return db == 'default'

        return None