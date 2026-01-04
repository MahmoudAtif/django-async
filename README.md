# Django Async App - Parallel ORM Queries

A Django application demonstrating async views with parallel ORM queries using Django best practices.

## Features

- Book model with various fields (title, author, category, price, etc.)
- 100 book fixtures for testing
- Async view running 4 parallel ORM queries with different filtrations
- Uses Django's `sync_to_async` and `asyncio.gather()` for parallel execution

## Project Structure

```
django-async-app/
├── books/                      # Main app
│   ├── fixtures/
│   │   └── books.json          # 100 book fixtures
│   ├── migrations/
│   ├── models.py               # Book model
│   ├── views.py                # Async view with parallel queries
│   ├── urls.py                 # App URLs
│   └── admin.py                # Admin configuration
├── project/                    # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── asgi.py
├── manage.py
└── generate_fixtures.py        # Script to generate fixtures
```

## Setup Instructions

1. **Activate Virtual Environment**
   ```bash
   source venv/bin/activate
   ```

2. **Install Dependencies** (Already done)
   ```bash
   pip install django
   ```

3. **Run Migrations** (Already done)
   ```bash
   python manage.py migrate
   ```

4. **Load Fixtures** (Already done)
   ```bash
   python manage.py loaddata books.json
   ```

## Running the Application

1. **Start Development Server**
   ```bash
   python manage.py runserver
   ```

2. **Access the Async View**
   ```
   http://localhost:8000/books/test-parallel-queries/
   ```

3. **Or use curl**
   ```bash
   curl http://localhost:8000/books/test-parallel-queries/
   ```

## The Async View

The view at `books/views.py` demonstrates Django best practices for async ORM queries:

### 4 Parallel Queries with Different Filtrations

1. **Fiction Books**: `Book.objects.filter(category='Fiction')`
2. **Available Books**: `Book.objects.filter(is_available=True)`
3. **Expensive Books**: `Book.objects.filter(price__gt=50).order_by('-price')`
4. **Recent Books**: `Book.objects.filter(published_date__gte=date(2023, 1, 1))`

### Django Best Practices Used

- Uses `@sync_to_async` decorator to wrap ORM queries
- Uses `asyncio.gather()` to execute queries in parallel
- Returns JSON response with results from all 4 queries
- Each query has different filtration criteria

### Example Response

```json
{
  "message": "Successfully executed 4 parallel ORM queries",
  "results": {
    "fiction_books": {
      "count": 4,
      "books": [...]
    },
    "available_books": {
      "count": 71,
      "books": [...]
    },
    "expensive_books": {
      "count": 56,
      "books": [...]
    },
    "recent_books": {
      "count": 26,
      "books": [...]
    }
  }
}
```

## Admin Interface

Access the Django admin to view and manage books:

1. **Create Superuser**
   ```bash
   python manage.py createsuperuser
   ```

2. **Access Admin**
   ```
   http://localhost:8000/admin/
   ```

## Regenerating Fixtures

If you need to regenerate the fixtures:

```bash
python generate_fixtures.py
python manage.py loaddata books.json
```

## Database

The project uses SQLite by default (`db.sqlite3`). The database already contains 100 books loaded from fixtures.

## Performance Comparison

The project includes both async (parallel) and sync (sequential) views for comparison:

### Available Endpoints

1. **Async Parallel Queries**: `http://localhost:8000/books/test-parallel-queries/`
   - Runs 4 queries in parallel using `asyncio.gather()`
   - Execution time: ~4-5ms

2. **Sync Sequential Queries**: `http://localhost:8000/books/test-sync-queries/`
   - Runs 4 queries sequentially (traditional approach)
   - Execution time: ~2-3ms

### Performance Notes

With SQLite and simple queries on small datasets, the synchronous approach may be faster due to lower overhead. The async approach shows significant benefits when:
- Using databases that support concurrent connections (PostgreSQL, MySQL)
- Queries involve network latency or external API calls
- Working with larger datasets or more complex queries
- Scaling to handle multiple concurrent requests

## Technologies

- Django 5.2.8 (Latest)
- Python 3.10+
- asyncio
- asgiref (for sync_to_async)
- SQLite
