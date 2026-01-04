import asyncio
import time
from django.http import JsonResponse
from .models import Book
from asgiref.sync import async_to_sync
from django.db.models.aggregates import Sum
import httpx


async def get_post(id):
    async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
        response = await client.get(f"https://ec2.shop/rds?json")
        response.raise_for_status()
        data = response.json()
        return data


async def get_user(id):
    async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
        response = await client.get(f"https://ec2.shop/rds?json")
        response.raise_for_status()
        data = response.json()
        return data


async def test_async_queries(request):
    start_time = time.time()

    results = await asyncio.gather(
        Book.objects.aaggregate(total_price=Sum("price")),
        Book.objects.acount(),
        Book.objects.acount(),
        Book.objects.acount(),
        Book.objects.aget(pk=2),
        Book.objects.aget(pk=3),
        Book.objects.aget(pk=4),
    )

    responses = await asyncio.gather(
        get_post(1),
        get_post(2),
        get_post(3),
        get_user(1),
        get_user(2),
    )

    total_price, count, count2, count3, obj2, obj3, obj4 = results
    execution_time = time.time() - start_time
    return JsonResponse(
        {
            "execution_type": "Async (Parallel)",
            "execution_time_seconds": round(execution_time, 4),
            "execution_time_ms": round(execution_time * 1000, 2),
            "books": [
                total_price["total_price"],
                count,
                count2,
                count3,
                obj2.title,
                obj3.title,
                obj4.title,
            ],
            "responses": responses,
        }
    )


def test_sync_queries(request):
    start_time = time.time()

    def get_books_count():
        count = Book.objects.count()
        return count

    def get_book(id):
        book = Book.objects.get(id=id)
        return book

    total_price = Book.objects.aggregate(total_price=Sum("price"))["total_price"]
    count = get_books_count()
    count2 = get_books_count()
    count3 = get_books_count()
    obj2 = get_book(2)
    obj3 = get_book(3)
    obj4 = get_book(4)

    
    # Call async functions from sync view using async_to_sync
    responses = []
    responses.append(async_to_sync(get_post)(1))
    responses.append(async_to_sync(get_post)(2))
    responses.append(async_to_sync(get_post)(3))
    responses.append(async_to_sync(get_user)(1))
    responses.append(async_to_sync(get_user)(2))
    execution_time = time.time() - start_time
    return JsonResponse(
        {
            "execution_type": "sync",
            "execution_time_seconds": round(execution_time, 4),
            "execution_time_ms": round(execution_time * 1000, 2),
            "books": [
                total_price,
                count,
                count2,
                count3,
                obj2.title,
                obj3.title,
                obj4.title,
            ],
            "responses": responses,
        }
    )


def list_books(request):
    """
    List all books from the database.
    Database routing is automatic based on ?country=egypt or ?country=usa
    """
    from project.middleware import get_current_country

    # Get all books (router will automatically use the correct database)
    books = Book.objects.all()

    # Get the country to show which database is being used
    country = get_current_country() or 'default'

    # Determine database used
    if country.lower() == 'egypt':
        db_used = 'django_async_db_shard_1'
    elif country.lower() == 'usa':
        db_used = 'django_async_db_shard_2'
    else:
        db_used = 'default'

    # Serialize books data
    books_data = []
    for book in books:
        books_data.append({
            'id': book.id,
            'title': book.title,
            'author': book.author,
            'isbn': book.isbn,
            'price': float(book.price) if book.price else None,
            'published_date': book.published_date.isoformat() if book.published_date else None,
        })

    return JsonResponse({
        'country': country,
        'database_used': db_used,
        'total_books': len(books_data),
        'books': books_data,
    })
