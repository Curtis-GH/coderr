"""Query parameters of the offer list."""

# 2. Third-party
from django.db.models import Q
from rest_framework import serializers

ORDERING_FIELDS = ['updated_at', '-updated_at', 'min_price', '-min_price']
LOOKUPS = {
    'creator_id': 'user_id',
    'min_price': 'min_price__gte',
    'max_delivery_time': 'min_delivery_time__lte',
}
# Largest number the database can compare.
MAX_ID = 2 ** 63 - 1


class OfferQuerySerializer(serializers.Serializer):
    """Validates the query parameters; invalid values give a 400."""

    creator_id = serializers.IntegerField(required=False, max_value=MAX_ID)
    min_price = serializers.FloatField(required=False)
    max_delivery_time = serializers.IntegerField(required=False)
    search = serializers.CharField(required=False)
    ordering = serializers.ChoiceField(ORDERING_FIELDS, required=False)


def filter_offers(queryset, query_params):
    """Applies filters, search and ordering to the annotated offers."""
    given = {key: value for key, value in query_params.items()
             if value.strip()}
    query = OfferQuerySerializer(data=given)
    query.is_valid(raise_exception=True)
    params = query.validated_data
    queryset = queryset.filter(
        **{LOOKUPS[key]: params[key] for key in LOOKUPS if key in params}
    )
    return search_and_order(queryset, params)


def search_and_order(queryset, params):
    """Searches title and description, then sorts."""
    if 'search' in params:
        term = params['search']
        queryset = queryset.filter(
            Q(title__icontains=term) | Q(description__icontains=term)
        )
    return queryset.order_by(params.get('ordering', '-updated_at'), '-id')
