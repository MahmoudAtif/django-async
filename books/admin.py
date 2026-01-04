from django.contrib import admin
from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'price', 'is_available', 'published_date')
    list_filter = ('category', 'is_available', 'author')
    search_fields = ('title', 'author', 'isbn')
    ordering = ('-created_at',)
