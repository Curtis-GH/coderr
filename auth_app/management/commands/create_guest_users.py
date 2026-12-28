"""Creates the two guest accounts the frontend uses for its guest login."""

# 2. Third-party
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

# 3. Local
from profile_app.models import UserProfile

GUEST_USERS = [
    ('andrey', 'asdasd', UserProfile.Type.CUSTOMER),
    ('kevin', 'asdasd24', UserProfile.Type.BUSINESS),
]


class Command(BaseCommand):
    """python manage.py create_guest_users"""

    help = 'Creates or resets the guest users of the frontend.'

    def handle(self, *args, **options):
        """Creates every guest user; safe to run more than once."""
        for username, password, profile_type in GUEST_USERS:
            self.create_guest(username, password, profile_type)
        self.stdout.write(self.style.SUCCESS('Guest users are ready.'))

    def create_guest(self, username, password, profile_type):
        """Creates one user with profile or resets its password."""
        user, _ = User.objects.get_or_create(
            username=username,
            defaults={'email': f'{username}@example.com'},
        )
        user.set_password(password)
        user.save()
        UserProfile.objects.update_or_create(
            user=user, defaults={'type': profile_type}
        )
