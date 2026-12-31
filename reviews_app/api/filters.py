"""Query parameters of the review list."""

# 2. Third-party
from rest_framework import serializers

ORDERING_FIELDS = ['updated_at', '-updated_at', 'rating', '-rating']
LOOKUPS = {
    'business_user_id': 'business_user_id',
    'reviewer_id': 'reviewer_id',
}
# Largest number the database can compare.
MAX_ID = 2 ** 63 - 1


class ReviewQuerySerializer(serializers.Serializer):
    """Validates the query parameters."""

    business_user_id = serializers.IntegerField(
        required=False, max_value=MAX_ID
    )
    reviewer_id = serializers.IntegerField(required=False, max_value=MAX_ID)
    ordering = serializers.ChoiceField(ORDERING_FIELDS, required=False)


def filter_reviews(queryset, params):
    """Applies the filled in parameters; blank ones are ignored."""
    filled = {name: value for name, value in params.items() if value.strip()}
    query = ReviewQuerySerializer(data=filled)
    query.is_valid(raise_exception=True)
    data = query.validated_data
    lookups = {
        LOOKUPS[name]: value
        for name, value in data.items() if name in LOOKUPS
    }
    queryset = queryset.filter(**lookups)
    if 'ordering' in data:
        return queryset.order_by(data['ordering'], '-id')
    return queryset
