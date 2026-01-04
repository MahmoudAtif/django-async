# Book API Usage Guide

## Setup Complete ✓

The REST API for Book model has been configured with:
- Django REST Framework
- Django Filters (all fields filterable)
- Search functionality
- Ordering/Sorting
- **Cursor-based Pagination** (optimal for 2M+ rows)

## API Endpoints

Base URL: `http://localhost:8000/books/api/books/`

### Available Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/books/api/books/` | List all books (paginated) |
| POST | `/books/api/books/` | Create a new book |
| GET | `/books/api/books/{id}/` | Retrieve a specific book |
| PUT | `/books/api/books/{id}/` | Update a book (full) |
| PATCH | `/books/api/books/{id}/` | Partial update a book |
| DELETE | `/books/api/books/{id}/` | Delete a book |

## Filter Examples

### Basic Filters

```bash
# Filter by title (case-insensitive contains)
GET /books/api/books/?title=Django

# Filter by author
GET /books/api/books/?author=Smith

# Filter by category
GET /books/api/books/?category=Fiction

# Filter by availability
GET /books/api/books/?is_available=true

# Filter by exact ISBN
GET /books/api/books/?isbn=9781234567890
```

### Price Range Filters

```bash
# Books with price >= 10
GET /books/api/books/?price_min=10

# Books with price <= 50
GET /books/api/books/?price_max=50

# Books between 10 and 50
GET /books/api/books/?price_min=10&price_max=50

# Exact price
GET /books/api/books/?price=25.99
```

### Date Range Filters

```bash
# Books published after 2020-01-01
GET /books/api/books/?published_date_after=2020-01-01

# Books published before 2023-12-31
GET /books/api/books/?published_date_before=2023-12-31

# Books published in a specific range
GET /books/api/books/?published_date_after=2020-01-01&published_date_before=2023-12-31
```

### Search (across multiple fields)

```bash
# Search in title, author, category, or ISBN
GET /books/api/books/?search=python
```

### Ordering/Sorting

```bash
# Sort by price (ascending)
GET /books/api/books/?ordering=price

# Sort by price (descending)
GET /books/api/books/?ordering=-price

# Sort by published date (newest first)
GET /books/api/books/?ordering=-published_date

# Sort by title
GET /books/api/books/?ordering=title

# Multiple sorting
GET /books/api/books/?ordering=-created_at,title
```

### Pagination (Cursor-Based)

```bash
# Get first page (100 items by default)
GET /books/api/books/

# Get next page (use cursor from response)
GET /books/api/books/?cursor=cD0yMDI0LTAxLTE1KzEwJTNBMzAlM0EwMA==

# Get previous page (use cursor from response)
GET /books/api/books/?cursor=cj0xJnA9MjAyNC0wMS0xNSsxMCUzQTMwJTNBMDA=

# Change page size (default is 100, max is 100)
GET /books/api/books/?page_size=50

# Combine with filters
GET /books/api/books/?price_min=10&cursor=cD0yMDI0...
```

**Note:** Cursor pagination doesn't support page numbers. Use `next` and `previous` URLs from the response.

### Combining Filters

```bash
# Fiction books, available, price between 10-50, sorted by price
GET /books/api/books/?category=Fiction&is_available=true&price_min=10&price_max=50&ordering=price

# Search for "python" books published after 2020, sorted by date
GET /books/api/books/?search=python&published_date_after=2020-01-01&ordering=-published_date
```

## Testing with cURL

### List Books
```bash
curl http://localhost:8000/books/api/books/
```

### Create a Book
```bash
curl -X POST http://localhost:8000/books/api/books/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Django for APIs",
    "author": "William S. Vincent",
    "published_date": "2022-01-15",
    "isbn": "9781735467221",
    "price": "39.99",
    "category": "Technology",
    "is_available": true
  }'
```

### Get a Specific Book
```bash
curl http://localhost:8000/books/api/books/1/
```

### Update a Book
```bash
curl -X PATCH http://localhost:8000/books/api/books/1/ \
  -H "Content-Type: application/json" \
  -d '{
    "price": "29.99",
    "is_available": false
  }'
```

### Delete a Book
```bash
curl -X DELETE http://localhost:8000/books/api/books/1/
```

### Filter Examples with cURL
```bash
# Filter by category
curl "http://localhost:8000/books/api/books/?category=Fiction"

# Price range
curl "http://localhost:8000/books/api/books/?price_min=10&price_max=50"

# Search
curl "http://localhost:8000/books/api/books/?search=python"

# Sort by price descending
curl "http://localhost:8000/books/api/books/?ordering=-price"
```

## Available Filter Fields

All fields can be filtered using the following patterns:

| Field | Filter Options |
|-------|----------------|
| `title` | `title`, `title__exact`, `title__icontains` |
| `author` | `author`, `author__exact`, `author__icontains` |
| `isbn` | `isbn`, `isbn__exact` |
| `category` | `category`, `category__exact`, `category__icontains` |
| `price` | `price`, `price__exact`, `price__gte`, `price__lte`, `price_min`, `price_max` |
| `published_date` | `published_date`, `published_date__exact`, `published_date__gte`, `published_date__lte`, `published_date_after`, `published_date_before` |
| `is_available` | `is_available` |
| `created_at` | `created_at`, `created_at__exact`, `created_at__gte`, `created_at__lte`, `created_after`, `created_before` |
| `updated_at` | `updated_at`, `updated_at__exact`, `updated_at__gte`, `updated_at__lte`, `updated_after`, `updated_before` |

## Response Format (Cursor Pagination)

```json
{
  "next": "http://localhost:8000/books/api/books/?cursor=cD0yMDI0LTAxLTE1KzEwJTNBMzAlM0EwMA==",
  "previous": null,
  "results": [
    {
      "id": 1,
      "title": "Sample Book",
      "author": "John Doe",
      "published_date": "2023-01-15",
      "isbn": "9781234567890",
      "price": "29.99",
      "category": "Fiction",
      "is_available": true,
      "created_at": "2024-01-01T10:00:00Z",
      "updated_at": "2024-01-01T10:00:00Z"
    }
  ]
}
```

**Note:** Cursor pagination doesn't include `count` (total items). The `next` and `previous` fields contain encoded cursors, not page numbers.

## Browsable API

Django REST Framework provides a browsable API interface. Simply visit any endpoint in your browser:

```
http://localhost:8000/books/api/books/
```

You'll see a user-friendly interface where you can:
- Browse the API
- Test filters using the form
- Create/update/delete records
- View available filter options
- Navigate using next/previous links

## Why Cursor Pagination?

With 2M+ books in the database, cursor pagination provides:

✅ **Consistent Performance**: All pages load in ~10-50ms (offset pagination gets slower for higher page numbers)
✅ **No Duplicates**: Items won't appear twice even if data changes during pagination
✅ **No Skipped Items**: Won't miss items when data is added/removed
✅ **Scalable**: Works efficiently with millions of rows

Trade-offs:
❌ No page numbers (can't jump to page 100)
❌ No total count
❌ Can only navigate forward/backward sequentially

Perfect for infinite scroll, feeds, and large datasets!
