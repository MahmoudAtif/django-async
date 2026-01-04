from django_filters import rest_framework as filters
from .models import Book


class BookFilter(filters.FilterSet):
    """Filter class for Book model with all fields"""

    # Text fields - exact, contains, and case-insensitive search
    title = filters.CharFilter(lookup_expr="icontains")
    author = filters.CharFilter(lookup_expr="icontains")
    isbn = filters.CharFilter(lookup_expr="exact")
    category = filters.CharFilter(lookup_expr="icontains")

    # Price range filters
    price_min = filters.NumberFilter(field_name="price", lookup_expr="gte")
    price_max = filters.NumberFilter(field_name="price", lookup_expr="lte")

    # Date range filters
    from_published_date = filters.DateFilter(
        field_name="published_date", lookup_expr="gte"
    )
    to_published_date = filters.DateFilter(
        field_name="published_date", lookup_expr="lte"
    )

    # Boolean filter
    is_available = filters.BooleanFilter()

    # Date time range filters for created_at and updated_at
    from_created = filters.DateTimeFilter(field_name="created_at", lookup_expr="gte")
    to_created = filters.DateTimeFilter(field_name="created_at", lookup_expr="lte")
    from_updated = filters.DateTimeFilter(field_name="updated_at", lookup_expr="gte")
    to_updated = filters.DateTimeFilter(field_name="updated_at", lookup_expr="lte")

    class Meta:
        model = Book
        fields = []  # Using explicit filters above instead of auto-generated ones
