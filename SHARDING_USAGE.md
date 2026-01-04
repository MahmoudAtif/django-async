# Database Sharding Usage Guide

This project now supports country-based database sharding for testing purposes.

## Database Configuration

Three databases are configured:
- `default` - django_async_db (fallback database)
- `django_async_db_shard_1` - For Egypt
- `django_async_db_shard_2` - For USA

## How It Works

The `CountryShardRouter` in [project/db_router.py](project/db_router.py) routes database operations based on the country hint:

- **Egypt** → `django_async_db_shard_1`
- **USA** → `django_async_db_shard_2`
- **Other/No country** → `default`

## Usage Examples

### In Views

To use the sharding mechanism, pass the `country` hint when querying:

```python
from books.models import Book

# Query books from Egypt shard
egypt_books = Book.objects.using('django_async_db_shard_1').all()

# Or use the router hint
egypt_books = Book.objects.db_manager(hints={'country': 'egypt'}).all()

# Query books from USA shard
usa_books = Book.objects.db_manager(hints={'country': 'usa'}).all()

# Query from default database
default_books = Book.objects.db_manager(hints={'country': 'canada'}).all()
```

### Saving to Specific Shard

```python
# Save to Egypt shard
book = Book(title="Book from Egypt", author="Author", isbn="123")
book.save(using='django_async_db_shard_1')

# Or using hints
book = Book(title="Book from Egypt", author="Author", isbn="123")
Book.objects.db_manager(hints={'country': 'egypt'}).create(
    title="Book from Egypt",
    author="Author",
    isbn="123"
)
```

### In API Views

To integrate with your API, you can extract the country from the request:

```python
from rest_framework.views import APIView
from rest_framework.response import Response

class BookListView(APIView):
    def get(self, request):
        country = request.query_params.get('country', 'default')

        # Use the router to get the appropriate database
        books = Book.objects.db_manager(hints={'country': country}).all()

        # Or explicitly
        if country.lower() == 'egypt':
            books = Book.objects.using('django_async_db_shard_1').all()
        elif country.lower() == 'usa':
            books = Book.objects.using('django_async_db_shard_2').all()
        else:
            books = Book.objects.using('default').all()

        return Response({'books': list(books.values())})
```

### Testing the Shards

```python
# Test Egypt shard
curl http://localhost:8000/api/books/?country=egypt

# Test USA shard
curl http://localhost:8000/api/books/?country=usa

# Test default
curl http://localhost:8000/api/books/
```

## Important Notes

1. **Migrations**: Already applied to all shards. If you add new migrations, run:
   ```bash
   source venv/bin/activate
   python manage.py migrate --database=django_async_db_shard_1
   python manage.py migrate --database=django_async_db_shard_2
   ```

2. **Case Insensitive**: Country matching is case-insensitive (Egypt, egypt, EGYPT all work)

3. **Relations**: The router allows relations only between objects in the same database

4. **Testing**: This is configured for testing purposes. For production, consider:
   - Connection pooling optimization
   - Read replicas
   - Geographic distribution
   - Automatic failover

## Configuration Files

- Database configs: [project/settings.py](project/settings.py:82-127)
- Router logic: [project/db_router.py](project/db_router.py)
