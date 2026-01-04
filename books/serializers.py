from rest_framework import serializers
from .models import Book


class BookSerializer(serializers.ModelSerializer):
    """Serializer for the Book model"""

    class Meta:
        model = Book
        fields = [
            'id',
            'title',
            'author',
            'published_date',
            'isbn',
            'price',
            'category',
            'is_available',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
