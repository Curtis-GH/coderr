"""App configuration of the info app."""

# 2. Third-party
from django.apps import AppConfig


class InfoAppConfig(AppConfig):
    """Configuration of the info app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'info_app'
