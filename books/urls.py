from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from .api_views import BookViewSet

app_name = "books"

# Create a router for the API
router = DefaultRouter()
router.register(r'api/books', BookViewSet, basename='book')

urlpatterns = [
    # Test views
    path(
        "test-async-queries/",
        views.test_async_queries,
        name="test_async_queries",
    ),
    path("test-sync-queries/", views.test_sync_queries, name="test_sync_queries"),

    # List all books (with sharding support)
    path("books/", views.list_books, name="list_books"),

    # API routes
    path('', include(router.urls)),
]
