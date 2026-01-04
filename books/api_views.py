from rest_framework import viewsets, filters
from rest_framework.pagination import PageNumberPagination, CursorPagination
from django_filters.rest_framework import DjangoFilterBackend
from .models import Book
from .serializers import BookSerializer
from .filters import BookFilter


class BookPagination(PageNumberPagination):
    """Offset-based pagination for Book API (traditional page numbers)"""

    page_size = 100
    page_size_query_param = "page_size"
    max_page_size = 100


class BookCursorPagination(CursorPagination):
    """
    Cursor-based pagination for Book API

    Advantages:
    - O(1) performance for all pages (offset degrades for large page numbers)
    - Consistent results even when data changes during pagination
    - No duplicates or skipped items
    - Perfect for 2M+ row datasets
    """

    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100
    ordering = "-created_at"  # Required for cursor pagination
    cursor_query_param = "cursor"


class BookViewSet(viewsets.ModelViewSet):
    """
    A ViewSet for viewing and editing Book instances.

    Uses cursor-based pagination for optimal performance with large datasets.

    Provides:
    - list: GET /api/books/
    - create: POST /api/books/
    - retrieve: GET /api/books/{id}/
    - update: PUT /api/books/{id}/
    - partial_update: PATCH /api/books/{id}/
    - destroy: DELETE /api/books/{id}/

    Filtering examples:
    - /api/books/?title=Django
    - /api/books/?author=Smith
    - /api/books/?price_min=10&price_max=50
    - /api/books/?category=Fiction
    - /api/books/?is_available=true
    - /api/books/?published_date_after=2020-01-01

    Pagination examples:
    - /api/books/ (first page)
    - /api/books/?cursor=cD0yMDI0... (next page using cursor from response)
    - /api/books/?page_size=50 (custom page size)

    Note: Cursor pagination provides consistent results and better performance
    than offset pagination for large datasets, but doesn't support page numbers.
    """

    queryset = Book.objects.all()
    serializer_class = BookSerializer
    pagination_class = BookCursorPagination

    # Enable filtering, searching, and ordering
    filter_backends = [
        DjangoFilterBackend,
        # filters.SearchFilter,
        # filters.OrderingFilter,
    ]

    # Use the custom filter class
    filterset_class = BookFilter

    # Search fields (used with ?search=query)
    search_fields = ["title", "author", "category", "isbn"]

    # Ordering fields (used with ?ordering=field or ?ordering=-field)
    ordering_fields = [
        "title",
        "author",
        "price",
        "published_date",
        "created_at",
        "updated_at",
    ]
    ordering = ["-created_at"]  # Default ordering
