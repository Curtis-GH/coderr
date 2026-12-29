"""Shared test data of the offer tests."""

# 2. Third-party
from django.contrib.auth.models import User

# 3. Local
from offers_app.models import Offer, OfferDetail
from profile_app.models import UserProfile


def create_user(username, profile_type='business'):
    """Creates a user together with a profile."""
    user = User.objects.create_user(username=username, first_name=username)
    UserProfile.objects.create(user=user, type=profile_type)
    return user


def detail_data(offer_type, price=100, days=5):
    """Request data of one package."""
    return {
        'title': f'{offer_type} design', 'revisions': 2,
        'delivery_time_in_days': days, 'price': price,
        'features': ['Logo'], 'offer_type': offer_type,
    }


def offer_data(**changes):
    """Request data of a complete offer."""
    data = {
        'title': 'Design', 'image': None, 'description': 'A package',
        'details': [
            detail_data('basic', 100, 5),
            detail_data('standard', 200, 7),
            detail_data('premium', 500, 10),
        ],
    }
    return {**data, **changes}


def create_offer(user, title='Design', price=100, days=5):
    """Stores an offer; the basic package has the lowest values."""
    offer = Offer.objects.create(
        user=user, title=title, description='A package'
    )
    for step, offer_type in enumerate(OfferDetail.Type.values):
        data = detail_data(offer_type, price + step * 100, days + step)
        OfferDetail.objects.create(offer=offer, **data)
    return offer
