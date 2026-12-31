"""Fills an empty database with example data for trying out the frontend."""

# 2. Third-party
from django.contrib.auth.models import User
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction

# 3. Local
from offers_app.models import Offer, OfferDetail
from orders_app.models import Order
from profile_app.models import UserProfile
from reviews_app.models import Review

TITLES = [
    'Logo Design', 'Website Design', 'Flyer Design', 'Video Editing',
    'Copywriting', 'SEO Check', 'App Prototype', 'Photo Retouching',
]
PACKAGES = [('basic', 100, 3), ('standard', 200, 5), ('premium', 400, 10)]


class Command(BaseCommand):
    """python manage.py create_demo_data"""

    help = 'Creates guest users, offers, an order and reviews.'

    @transaction.atomic
    def handle(self, *args, **options):
        """Safe to run more than once."""
        call_command('create_guest_users', stdout=self.stdout)
        customer = User.objects.get(username='andrey')
        business = User.objects.get(username='kevin')
        studio = self.create_studio()
        for index, title in enumerate(TITLES):
            self.create_offer(business if index % 2 == 0 else studio, title)
        self.create_order(customer, business)
        self.create_reviews(customer, business, studio)
        self.stdout.write(self.style.SUCCESS('Demo data is ready.'))

    def create_studio(self):
        """A second business user who cannot log in."""
        user, created = User.objects.get_or_create(
            username='demo_studio',
            defaults={'first_name': 'Demo', 'last_name': 'Studio'},
        )
        if created:
            user.set_unusable_password()
            user.save()
        UserProfile.objects.get_or_create(
            user=user, defaults={'type': UserProfile.Type.BUSINESS}
        )
        return user

    def create_offer(self, user, title):
        """One offer with its three packages."""
        offer, created = Offer.objects.get_or_create(
            user=user, title=title,
            defaults={'description': f'{title} for your business.'},
        )
        if created:
            for offer_type, price, days in PACKAGES:
                self.create_package(offer, offer_type, price, days)

    def create_package(self, offer, offer_type, price, days):
        """One package of an offer."""
        OfferDetail.objects.create(
            offer=offer, offer_type=offer_type, price=price,
            title=f'{offer.title} {offer_type}', revisions=2,
            delivery_time_in_days=days, features=[offer.title, 'Support'],
        )

    def create_order(self, customer, business):
        """A running order between the two guest users."""
        detail = OfferDetail.objects.filter(offer__user=business).first()
        Order.objects.get_or_create(
            customer_user=customer, business_user=business,
            title=detail.title,
            defaults={
                'revisions': detail.revisions, 'price': detail.price,
                'delivery_time_in_days': detail.delivery_time_in_days,
                'features': detail.features, 'offer_type': detail.offer_type,
            },
        )

    def create_reviews(self, customer, business, studio):
        """The guest customer rates both business users."""
        for user, rating in ((business, 5), (studio, 4)):
            Review.objects.get_or_create(
                reviewer=customer, business_user=user,
                defaults={'rating': rating, 'description': 'Great work!'},
            )
