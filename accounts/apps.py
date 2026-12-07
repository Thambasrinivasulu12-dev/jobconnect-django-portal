from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'

    def ready(self):
        # Import signals so UserProfile is auto-created for every new User.
        import accounts.signals  # noqa: F401
